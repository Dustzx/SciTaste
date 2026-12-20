"""Extract candidate figure regions only from explicit, allowlisted scholarly links."""

import hashlib
import re
import secrets
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import interaction as it
import taste_workflow as tw
from taste_workflow import (
    TasteError,
    _atomic,
    _lock,
    _now,
    _owner,
    _read,
    digest,
    ident,
    text,
)

try:
    import requests
    from defusedxml.ElementTree import fromstring
except ImportError:
    requests = None

SLOTS = threading.BoundedSemaphore(2)
LIMIT = 32 * 1024 * 1024


def canonical(raw):
    url = urlsplit(text(raw, "论文链接", 1200))
    host = url.netloc.lower()
    p = url.path
    if url.scheme not in ("http", "https") or "\\" in raw or ".." in p or "//" in p:
        raise TasteError(400, "需要受支持的论文链接")
    if host in ("arxiv.org", "www.arxiv.org", "export.arxiv.org"):
        m = re.fullmatch(
            r"/(?:pdf|abs|html)/([0-9]{4}\.[0-9]{4,5}(?:v\d+)?)(?:\.pdf)?/?", p
        )
        if m:
            return "https://arxiv.org/pdf/" + m[1], "arXiv"
    if host == "aclanthology.org" and re.fullmatch(
        r"/[\w-]+\.[\w.-]+(?:/)?", p, re.ASCII
    ):
        return "https://aclanthology.org" + p.rstrip("/").removesuffix(
            ".pdf"
        ) + ".pdf", "ACL Anthology"
    if host == "openreview.net" and p in ("/forum", "/pdf"):
        code = parse_qs(url.query).get("id", [""])[0]
        if re.fullmatch(r"[a-zA-Z0-9_-]{4,60}", code):
            return "https://openreview.net/pdf?id=" + code, "OpenReview"
    if (
        host == "openaccess.thecvf.com"
        and re.fullmatch(
            r"/content[/\w-]*/(html|papers)/[\w.,+%-]+\.(?:html|pdf)", p, re.ASCII
        )
        and "%" not in p
    ):
        return "https://openaccess.thecvf.com" + p.replace(
            "/html/", "/papers/"
        ).removesuffix(".html").removesuffix(".pdf") + ".pdf", "CVF"
    if host in (
        "papers.nips.cc",
        "proceedings.neurips.cc",
        "papers.neurips.cc",
    ) and re.fullmatch(
        r"/paper(?:_files/paper)?/\d{4}/(?:hash|file)/[0-9a-f]{32}-(?:Abstract|Paper)[a-zA-Z_-]*\.(?:html|pdf)",
        p,
    ):
        return "https://proceedings.neurips.cc" + p.replace("/hash/", "/file/").replace(
            "-Abstract", "-Paper"
        ).removesuffix(".html").removesuffix(".pdf") + ".pdf", "NeurIPS"
    raise TasteError(
        400, "支持 arXiv、ACL Anthology、CVF、NeurIPS 和 OpenReview 论文页或 PDF 链接"
    )


def download(url):
    start = time.monotonic()
    try:
        with requests.get(
            url,
            stream=True,
            timeout=(8, 25),
            allow_redirects=False,
            headers={
                "Accept": "application/pdf",
                "User-Agent": "SciTaste local paper reader/1.0",
            },
        ) as res:
            if res.status_code != 200:
                raise TasteError(
                    422, f"论文站点返回 {res.status_code}，请使用公开 PDF 直链"
                )
            blob = bytearray()
            for block in res.iter_content(65536):
                if time.monotonic() - start > 65 or len(blob) + len(block) > LIMIT:
                    raise TasteError(422, "下载超时或超过 32 MiB")
                blob.extend(block)
    except requests.RequestException as exc:
        raise TasteError(502, "暂时无法下载论文，请检查链接或网络") from exc
    if not blob.startswith(b"%PDF-"):
        raise TasteError(422, "未取得公开 PDF")
    return bytes(blob)


def poppler(cwd, *args):
    try:
        return subprocess.run(
            ["prlimit", "--as=1073741824", "--cpu=12", "--fsize=25165824", "--", *args],
            env={"PATH": "/usr/bin:/bin", "HOME": str(cwd), "LANG": "C.UTF-8"},
            cwd=cwd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=16,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise TasteError(422, "PDF 解析失败，可能已加密、文件过大或不可读") from exc


def locate(page):
    width, height = float(page.get("width")), float(page.get("height"))
    if not (1 < width < 1e5 and 1 < height < 1e5):
        return []
    rows = []
    for line in page.findall(".//{*}line"):
        s = " ".join(w.text or "" for w in line.findall("{*}word"))
        rows.append(
            (
                float(line.get("xMin")) / width,
                float(line.get("xMax")) / width,
                float(line.get("yMin")) / height,
                float(line.get("yMax")) / height,
                s,
            )
        )
    result = []
    for left, right, top, bot, s in sorted(rows, key=lambda v: v[2]):
        m = re.match(
            r"^(?:Figure|Fig\.?)\s*([A-Z]?\d+(?:\.\d+)?)[.:：](?:\s+|$)", s, re.I
        )
        if not m or top < 0.085:
            continue
        a, b = (
            (0.5, 0.96)
            if left > 0.495
            else ((0.04, 0.5) if right < 0.51 and left < 0.2 else (0.04, 0.96))
        )
        # Captions normally follow the diagram. Stop at a preceding paragraph,
        # leaving short labels inside the figure. Keep the printed page number.
        above = [
            y2
            for x1, x2, y1, y2, st in rows
            if y2 < top - 0.055
            and y2 > 0.05
            and min(x2, b) - max(x1, a) > 0.17
            and len(st) > 50
            and x1 < a + 0.16
        ]
        y = max([0.035, top - 0.54] + above) + 0.004
        if top - y < 0.095:
            y = max(0.03, top - 0.32)
        result.append((m[1], s[:145], a, b, y, top - 0.004))
    return result


def extract(blob, url, venue):
    rows = []
    seen = set()
    page_previews = {}
    sha = hashlib.sha256(blob).hexdigest()
    with tempfile.TemporaryDirectory(dir=tw.STORE) as tmp:
        cwd = Path(tmp).resolve()
        (cwd / "paper.pdf").write_bytes(blob)
        poppler(cwd, "pdftotext", "-l", "32", "-bbox-layout", "paper.pdf", "paper.xml")
        raw = (cwd / "paper.xml").read_bytes()
        pages = fromstring(re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]", b"", raw)).findall(
            ".//{*}page"
        )
        words = (
            [
                " ".join((w.text or "") for w in l.findall("{*}word"))
                for l in pages[0].findall(".//{*}line")
            ]
            if pages
            else []
        )
        title = next(
            (
                v.strip()[:88]
                for v in words[:14]
                if len(v) > 12 and "arXiv:" not in v and "Proceedings of" not in v
            ),
            venue,
        )
        start = time.monotonic()

        def render(p, n, fig, cap, a, b, y, t):
            w, h = float(p.get("width")), float(p.get("height"))
            scale = 1720 / max(w, h * 0.72)
            W, H = int(w * scale), int(h * scale)
            poppler(
                cwd,
                "pdftoppm",
                "-f",
                str(n),
                "-l",
                str(n),
                "-singlefile",
                "-scale-to-x",
                str(W),
                "-scale-to-y",
                str(H),
                "-x",
                str(int(W * a)),
                "-y",
                str(int(H * y)),
                "-W",
                str(int(W * (b - a))),
                "-H",
                str(int(H * (t - y))),
                "-png",
                "paper.pdf",
                "region",
            )
            asset = tw._asset(cwd / "region.png", local=True)
            if asset["sha256"] not in seen:
                seen.add(asset["sha256"])
                rows.append(
                    dict(
                        title=title,
                        venue=venue,
                        figure=fig + " · p." + str(n),
                        url=url + "#page=" + str(n),
                        insight=cap,
                        traits=[],
                        asset=asset,
                        id=asset["sha256"],
                        pdf_sha=sha,
                    )
                )

        for n, page in enumerate(pages, 1):
            for fid, cap, a, b, y, t in locate(page):
                if len(rows) >= 24 or time.monotonic() - start > 42:
                    break
                render(page, n, "Fig. " + fid, cap, a, b, y, t)
                if n not in page_previews:
                    page_previews[n] = page
        for n, page in page_previews.items():
            if time.monotonic() - start > 55:
                break
            render(page, n, "整页预览", "图文排版与原页上下文", 0, 1, 0, 1)
        if not rows:
            for n, page in enumerate(pages[:6], 1):
                if time.monotonic() - start > 42:
                    break
                render(
                    page, n, "整页预览", "未可靠识别图注，请打开原文核对", 0, 1, 0, 1
                )
    if not rows:
        raise TasteError(422, "未找到可读的图页")
    return rows


def scan(owner, data):
    if requests is None:
        raise TasteError(503, "本机尚未安装论文导入依赖，请在仓库根目录安装 .[workspace] 并检查 Poppler 与 prlimit")
    url, venue = canonical(data.get("url"))
    if not SLOTS.acquire(False):
        raise TasteError(429, "已有论文正在解析，稍后再试")
    try:
        tw.STORE.mkdir(parents=True, exist_ok=True)
        cards = extract(download(url), url, venue)
    finally:
        SLOTS.release()
    token = secrets.token_hex(16)
    record = dict(token=token, cards=cards, url=url)
    _atomic(_owner(owner) / "imports" / (token + ".json"), record)
    return record


def source(owner, token):
    file = _owner(owner) / "imports" / (ident(token) + ".json")
    if not file.is_file():
        raise TasteError(404, "找不到本次解析")
    return _read(file)


def image(owner, token, cid):
    item = next((c for c in source(owner, token)["cards"] if c["id"] == cid), None)
    if not item:
        raise TasteError(404, "没有这张图")
    a = item["asset"]
    raw = (tw.STORE / "assets" / a["filename"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != cid:
        raise TasteError(409, "请重新解析原文")
    return a["mime"], raw


def attach(owner, d):
    deck = source(owner, d.get("token"))
    chosen = d.get("chosen")
    by_id = {c["id"]: c for c in deck["cards"]}
    if (
        not isinstance(chosen, list)
        or not chosen
        or any(not isinstance(i, str) or i not in by_id for i in chosen)
    ):
        raise TasteError(400, "请选中有效图片")
    with _lock(_owner(owner)), _lock(it.directory()):
        if d.get("id"):
            r = it.read(d["id"], owner)
            if r["revision"] != d.get("revision") or r["deck_sha"] != d.get("deck_sha"):
                raise TasteError(409, "请刷新选图轮次")
        else:
            r = dict(
                id=secrets.token_hex(16),
                owner=owner,
                bounds=tw._scope(d),
                thread=None,
                title=text(d.get("title"), "标题", 150),
                revision=0,
                state="open",
                events=[],
                cards=[],
            )
        old = {c["id"] for c in r["cards"]}
        extra = [c for c in deck["cards"] if c["id"] in chosen and c["id"] not in old]
        if len(r["cards"]) + len(extra) > 160:
            raise TasteError(400, "本轮最多 160 张")
        if extra:
            r["cards"].extend(extra)
            r.update(
                deck_sha=digest(r["cards"]),
                revision=r["revision"] + 1,
                updated=_now(),
                owner=owner,
            )
            if r["state"] == "more":
                r["state"] = "open"
            _atomic(it.path(r["id"]), r)
        return dict(id=r["id"], revision=r["revision"], added=len(extra))
