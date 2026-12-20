"""Local reference choices. A waiting agent reads events, never shell commands."""

import argparse
import hashlib
import json
import os
import secrets
import time
from pathlib import Path
from urllib.parse import urlsplit

import taste_workflow as tw
from taste_workflow import TasteError, _atomic, _lock, _now, _read, digest, ident, text


def directory():
    return tw.STORE / "interactions"


def path(rid):
    return directory() / (ident(rid) + ".json")


def thread():
    return digest(text(os.environ.get("CODEX_THREAD_ID"), "CODEX_THREAD_ID", 160))


def read(rid, owner=None):
    if not path(rid).is_file():
        raise TasteError(404, "找不到这轮选图，请打开原链接")
    r = _read(path(rid))
    if owner is not None and r["owner"] not in (None, owner):
        raise TasteError(403, "该轮次已由另一浏览器提交，请用原浏览器进入")
    if r["id"] != rid or digest(r["cards"]) != r["deck_sha"]:
        raise TasteError(409, "参考版本有变化，请重新核查")
    return r


def load_cards(file):
    data = _read(file)
    if not isinstance(data["cards"], list) or not 1 <= len(data["cards"]) <= 80:
        raise TasteError(400, "一次导入 1–80 张参考")
    cards = []
    for c in data["cards"]:
        v = {
            k: text(c[k], k, 200 if k != "url" else 900)
            for k in ("title", "venue", "figure", "url", "insight")
        }
        u = urlsplit(v["url"])
        if u.scheme != "https" or not u.hostname or u.username or u.password:
            raise TasteError(400, "请提供公开论文 HTTPS 来源")
        if not isinstance(c["traits"], list) or not 1 <= len(c["traits"]) <= 8:
            raise TasteError(400, "每张图须标注 1–8 个可见特征")
        v["traits"] = list(dict.fromkeys(text(x, "参考特征", 32) for x in c["traits"]))
        a = tw._asset(c["asset_path"], local=True, base=file.parent)
        if not a or not a["mime"].startswith("image/"):
            raise TasteError(400, "请先提取论文原图")
        cards.append(dict(v, asset=a, id=a["sha256"]))
    return data, cards


def create(file, rid=None):
    data, cards = load_cards(file)
    with _lock(directory()):
        if rid:
            r = read(rid)
            if (
                r["thread"] != thread()
                or r["state"] != "more"
                or tw._scope(data) != r["bounds"]
            ):
                raise TasteError(409, "会话、请求状态或范围不符")
            cards = r["cards"] + cards
        else:
            rid = secrets.token_hex(16)
            r = dict(
                id=rid,
                thread=thread(),
                owner=None,
                bounds=tw._scope(data),
                title=text(data["title"], "标题", 150),
                revision=0,
                events=[],
                state="open",
            )
        if len({c["id"] for c in cards}) != len(cards) or len(cards) > 160:
            raise TasteError(400, "存在重复图或超过 160 张")
        r.update(
            state="open",
            cards=cards,
            deck_sha=digest(cards),
            revision=r["revision"] + 1,
            updated=_now(),
        )
        _atomic(path(rid), r)
    return dict(
        id=rid,
        count=len(cards),
        url="http://127.0.0.1:8765/#/inspiration?request=" + rid,
    )


def records(owner):
    for f in directory().glob("*.json"):
        r = _read(f)
        if r.get("owner") == owner:
            yield r


def memory(owner, bounds, exclude=None):
    # Only deliberate, reusable decisions contribute. Each round counts once per trait.
    rows = []
    for r in records(owner):
        if r["bounds"] != bounds or r["id"] == exclude or r["state"] != "done":
            continue
        e = r["events"][-1]
        if e["reuse"]:
            rows.append(
                dict(
                    request_id=r["id"],
                    revision=e["revision"],
                    submitted=e["at"],
                    keep=e["keep"],
                    avoid=e["avoid"],
                    note=e["note"],
                    selected=e["selected"],
                    rules=e.get("rules", []),
                    references=[
                        dict(
                            id=c["id"],
                            title=c["title"],
                            figure=c["figure"],
                            url=c["url"],
                        )
                        for c in r["cards"]
                        if c["id"] in e["selected"]
                    ][:12],
                    deck_sha=e["version"],
                )
            )
    if not rows:
        return None
    rows.sort(key=lambda x: x["submitted"], reverse=True)
    traits = {}
    for row in rows:
        for side in ("keep", "avoid"):
            for label in row[side]:
                traits.setdefault(label, {"keep": 0, "avoid": 0})[side] += 1
    return dict(
        rounds=len(rows),
        traits=traits,
        evidence=rows[:8],
        history_sha=digest(rows),
        rule="Use only explicit keep/avoid, confirmed rule directions and notes. For rules, title describes the preference and apply is a context-specific example. Preserve conflicts. Selected references alone do not confirm a rule.",
    )


def reflect(file, rid, revision):
    """Attach model hypotheses to the specific decision, never to confirmed memory."""
    data = _read(file)
    with _lock(directory()):
        r = read(rid)
        if (
            r["thread"] != thread()
            or r["state"] != "done"
            or r["events"][-1]["revision"] != revision
        ):
            raise TasteError(409, "请重新读取同一会话的有效选择")
        event = r["events"][-1]
        if data.get("selected") != event["selected"] or "reflection" in r:
            raise TasteError(409, "参考图已改变或本轮已有建议")
        options = []
        if not 1 <= len(data["suggestions"]) <= 5:
            raise TasteError(400, "请凝练为 1–5 条可独立判断的建议")
        for h in data["suggestions"]:
            item = {k: text(h[k], k, 250) for k in ("title", "observation", "apply")}
            if h["source"] not in event["selected"]:
                raise TasteError(400, "建议须引用本轮实际选择")
            image(r["owner"], rid, h["source"])
            item["source"] = h["source"]
            item["key"] = digest(item)
            options.append(item)
        if len({h["key"] for h in options}) != len(options):
            raise TasteError(400, "建议重复")
        preview = None
        if data.get("preview"):
            preview = tw._asset(data["preview"], local=True, base=file.parent)
            if not preview["mime"].startswith("image/"):
                raise TasteError(400, "预览须为图片")
        reflection = dict(suggestions=options, preview=preview, based_on=revision)
        reflection["sha"] = digest(reflection)
        r["reflection"] = reflection
        _atomic(path(rid), r)
        return dict(id=rid, revision=revision, proposed=len(options), confirmed=False)


def listing(owner):
    return sorted(
        [
            {k: r[k] for k in ("id", "title", "bounds", "updated", "state")}
            for r in records(owner)
        ],
        key=lambda x: x["updated"],
        reverse=True,
    )


def personal(owner, bounds):
    import taste_profile

    return taste_profile.match(owner, bounds["project_id"], bounds["stage"])


def view(owner, rid):
    r = read(rid, owner)
    out = {
        k: r[k]
        for k in ("id", "title", "bounds", "revision", "state", "deck_sha", "cards")
    }
    out["reflection"] = r.get("reflection")
    out["agent_linked"] = r["thread"] is not None
    out["personal_profile"] = personal(owner, r["bounds"])
    out["previous"] = memory(owner, r["bounds"], rid)
    out["decision"] = (
        r["events"][-1] if r["events"] and r["state"] != "withdrawn" else None
    )
    return out


def image(owner, rid, cid):
    r = read(rid, owner)
    c = next((c for c in r["cards"] if c["id"] == cid), None)
    preview = r.get("reflection", {}).get("preview")
    if preview and preview["sha256"] == cid:
        c = {"asset": preview}
    if not c:
        raise TasteError(404, "无此参考")
    raw = (tw.STORE / "assets" / c["asset"]["filename"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != cid:
        raise TasteError(409, "参考图已改变")
    return c["asset"]["mime"], raw


def submit(owner, data):
    if not isinstance(data, dict):
        raise TasteError(400, "需要提交选图记录")
    rid = ident(data.get("id"))
    with _lock(tw._owner(owner)), _lock(directory()):
        r = read(rid, owner)
        if (
            type(data.get("revision")) is not int
            or r["revision"] != data["revision"]
            or data.get("deck_sha") != r["deck_sha"]
        ):
            raise TasteError(409, "此页已过期，请刷新后核对最新版本")
        action = data.get("action")
        if action == "refine":
            ref = r.get("reflection")
            if (
                r["state"] != "done"
                or not ref
                or ref["sha"] != data.get("reflection_sha")
            ):
                raise TasteError(409, "建议已改变，请刷新再确认")
            votes = data.get("votes")
            opts = {row["key"]: row for row in ref["suggestions"]}
            if not isinstance(votes, dict) or any(
                k not in opts or v not in ("keep", "avoid") for k, v in votes.items()
            ):
                raise TasteError(400, "建议与版本不符")
            original = r["events"][-1]
            event = dict(
                original,
                at=_now(),
                revision=r["revision"] + 1,
                refined=True,
                rules=[dict(opts[k], direction=v) for k, v in votes.items()],
                note=text(data.get("note", ""), "说明", 600, empty=True),
                reuse=data.get("reuse") is True,
                reflection_sha=ref["sha"],
            )
            r["events"].append(event)
            r.update(updated=event["at"], revision=event["revision"])
            _atomic(path(rid), r)
            return view(owner, rid)
        if action not in ("more", "done", "skip", "withdrawn"):
            raise TasteError(400, "未知动作")
        if (action == "withdrawn" and r["state"] != "done") or (
            action == "more" and r["state"] != "open"
        ):
            raise TasteError(409, "当前轮次不能执行该操作")
        event = dict(
            at=_now(), action=action, version=r["deck_sha"], revision=r["revision"] + 1
        )
        if action in ("done", "more"):
            ids = {c["id"] for c in r["cards"]}
            traits = {v for c in r["cards"] for v in c["traits"]}
            for k, allowed in [("selected", ids), ("keep", traits), ("avoid", traits)]:
                vs = data.get(k, [])
                if (
                    not isinstance(vs, list)
                    or any(not isinstance(v, str) or v not in allowed for v in vs)
                    or len(set(vs)) != len(vs)
                ):
                    raise TasteError(400, "无效或重复的选项")
                event[k] = vs
            if set(event["keep"]) & set(event["avoid"]):
                raise TasteError(400, "请核对相互矛盾的特征")
            if action == "done" and not event["selected"]:
                raise TasteError(400, "请选择参考图或主动跳过")
            event["note"] = text(data.get("note", ""), "补充说明", 600, empty=True)
            event["reuse"] = action == "done" and data.get("reuse") is True
            for cid in event["selected"]:
                image(owner, rid, cid)
        r["events"].append(event)
        if "reflection" in r:
            r.setdefault("previous_reflections", []).append(r.pop("reflection"))
        r.update(
            revision=event["revision"], owner=owner, state=action, updated=event["at"]
        )
        _atomic(path(rid), r)
    return view(owner, rid)


def wait(rid, timeout, after):
    end = time.monotonic() + timeout
    filename = path(rid)
    last = None
    while True:
        st = filename.stat()
        if last != (st.st_ino, st.st_mtime_ns):
            last = (st.st_ino, st.st_mtime_ns)
            r = read(rid)
            if r["thread"] != thread():
                raise TasteError(403, "请在发起选图的原会话中接收")
            if r["state"] != "open" and r["events"][-1]["revision"] > after:
                event = r["events"][-1]
                refs = []
                for cid in event.get("selected", []):
                    image(r["owner"], rid, cid)
                    c = next(c for c in r["cards"] if c["id"] == cid)
                    refs.append(
                        dict(c, file=str(tw.STORE / "assets" / c["asset"]["filename"]))
                    )
                return dict(
                    id=rid,
                    **r["bounds"],
                    event=event,
                    references=refs,
                    personal_profile=personal(r["owner"], r["bounds"]),
                    previous=memory(r["owner"], r["bounds"], rid),
                    guardrails=tw.GUARDRAILS,
                )
        remaining = end - time.monotonic()
        if remaining <= 0:
            return dict(id=rid, state="timeout", revision=r["revision"])
        time.sleep(min(0.4, remaining))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    for name in ("create", "extend", "wait", "reflect"):
        p = sub.add_parser(name)
        if name != "create":
            p.add_argument("--request-id", required=True)
        if name == "wait":
            p.add_argument("--timeout", type=int, default=900)
            p.add_argument("--after", type=int, default=0)
        else:
            p.add_argument("--file", type=Path, required=True)
            if name == "reflect":
                p.add_argument("--revision", type=int, required=True)
    a = cli.parse_args()
    if a.action == "reflect":
        print(json.dumps(reflect(a.file, a.request_id, a.revision), ensure_ascii=False))
        return
    out = (
        wait(a.request_id, a.timeout, a.after)
        if a.action == "wait"
        else create(a.file, getattr(a, "request_id", None))
    )
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
