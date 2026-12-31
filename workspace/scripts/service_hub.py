"""Optional SciTaste service for accounts, device discovery and public content."""

import argparse
import hashlib
import io
import json
import os
import re
import secrets
import threading
import time
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import research_community as community
from taste_workflow import TasteError

ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "workspace/hub"
TTL = 90
SCHEMA = """
CREATE TABLE IF NOT EXISTS hub_nodes(
 id TEXT PRIMARY KEY, owner INTEGER NOT NULL REFERENCES member,
 label TEXT NOT NULL, kind TEXT NOT NULL, proof TEXT UNIQUE NOT NULL, seen INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS hub_owner ON hub_nodes(owner);
CREATE TABLE IF NOT EXISTS hub_invites(
 owner INTEGER PRIMARY KEY REFERENCES member, label TEXT NOT NULL,
 proof TEXT UNIQUE NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS hub_news(
 id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, title TEXT NOT NULL,
 at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS hub_read(
 owner INTEGER PRIMARY KEY REFERENCES member, upto INTEGER NOT NULL);
"""


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def setup():
    with community.database() as db:
        db.executescript(SCHEMA)


def publish(kind, title):
    if kind not in ("公告", "版本", "技能"):
        raise ValueError("未知类型")
    with community.database() as db:
        db.execute(
            "INSERT INTO hub_news(kind,title,at) VALUES(?,?,?)",
            (kind, community.line(title, 180), int(time.time())),
        )


def catalog():
    rows = json.loads((ROOT / "skills/catalog.json").read_text())["skills"]
    return {r["id"]: r for r in rows if re.fullmatch("[a-z0-9-]+", r["id"])}


def bundle(name):
    item = catalog().get(name)
    if not item:
        raise TasteError(404, "技能不存在")
    base = (ROOT / "skills" / name).resolve()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in item["files"]:
            path = (base / rel).resolve()
            if (
                base not in path.parents
                or not path.is_file()
                or path.relative_to(base).as_posix() != rel
            ):
                raise TasteError(404, "技能清单不完整")
            z.write(path, name + "/" + rel)
    return buffer.getvalue()


def fields(q, *names):
    if set(q) != set(names) or any(not isinstance(v, str) for v in q.values()):
        raise TasteError(400, "请检查输入字段")


def identity(db, token, now):
    row = db.execute(
        """SELECT member,nickname FROM session JOIN member ON member=id
        WHERE digest=? AND expires>?""",
        (digest(token), now),
    ).fetchone()
    if not row:
        raise TasteError(401, "请登录研究岛账号")
    return community.roles.owner(db, row["member"]), row["nickname"]


def label(name):
    if not re.fullmatch(r"[\w -]{1,32}", name.strip()):
        raise TasteError(400, "请使用 1 至 32 个汉字、字母、数字、空格或短横线")
    return name.strip()


def create_node(db, owner, name, kind, now):
    if db.execute("SELECT count(*) FROM hub_nodes WHERE owner=?", (owner,)).fetchone()[0] >= 32:
        raise TasteError(409, "请先移除不用的设备")
    key = secrets.token_urlsafe(32)
    node = str(uuid.uuid4())
    db.execute(
        "INSERT INTO hub_nodes VALUES(?,?,?,?,?,?)", (node, owner, name, kind, digest(key), now)
    )
    return dict(node=node, key=key, interval=30)


def dispatch(op, q, token):
    now = int(time.time())
    if op in ("register", "login"):
        fields(q, "name", "password")
        data, key = community.request("", dict(action=op, look=[0, 0, 0, 1, 0], **q))
        return dict(name=data["me"]["name"], session=key)
    if op == "feed":
        fields(q)
        data, _ = community.request("")
        return dict(
            cards=[
                dict(author=c["author"]["name"], text=c["rule"], topic=c["dimension"])
                for c in data["cards"][:12]
            ],
            dimensions=data["dimensions"],
        )
    if op == "skills":
        fields(q)
        return dict(
            skills=[
                {k: r[k] for k in ("id", "name", "version", "description")}
                for r in catalog().values()
            ]
        )
    if op in ("logout", "post"):
        fields(q, *(() if op == "logout" else ("dimension", "rule")))
        with community.database() as db:
            identity(db, token, now)
            actor = db.execute(
                "SELECT member FROM session WHERE digest=?", (digest(token),)
            ).fetchone()[0]
        community.request(token, dict(action=op, actor=actor, direction="keep", **q))
        return {}
    with community.database() as db:
        if op not in ("home", "news"):
            db.execute("BEGIN IMMEDIATE")
        if op == "redeem":
            fields(q, "invite")
            row = db.execute(
                "SELECT * FROM hub_invites WHERE proof=? AND expires>?", (digest(q["invite"]), now)
            ).fetchone()
            if not row:
                raise TasteError(403, "连接码无效、已使用或已过期")
            result = create_node(db, row["owner"], row["label"], "station", now)
            db.execute("DELETE FROM hub_invites WHERE owner=?", (row["owner"],))
            return result
        if op == "heartbeat":
            fields(q, "node", "protocol")
            if q["protocol"] != "1":
                raise TasteError(400, "协议不匹配")
            if not db.execute(
                "UPDATE hub_nodes SET seen=? WHERE id=? AND proof=?",
                (now, q["node"], digest(token)),
            ).rowcount:
                raise TasteError(403, "设备已移除")
            return dict(interval=30)
        news = [dict(r) for r in db.execute("SELECT * FROM hub_news ORDER BY id DESC LIMIT 30")]
        if op == "news":
            fields(q)
            return dict(news=news)
        owner, name = identity(db, token, now)
        if op == "home":
            fields(q)
            nodes = [
                dict(r, online=0 <= now - r["seen"] < TTL)
                for r in db.execute(
                    "SELECT id,label,kind,seen FROM hub_nodes WHERE owner=? ORDER BY rowid DESC",
                    (owner,),
                )
            ]
            read = db.execute("SELECT upto FROM hub_read WHERE owner=?", (owner,)).fetchone()
            return dict(name=name, nodes=nodes, read=read[0] if read else 0, news=news)
        if op == "read":
            fields(q, "id")
            if not any(str(n["id"]) == q["id"] for n in news):
                raise TasteError(400, "通知不存在")
            db.execute(
                """INSERT INTO hub_read VALUES(?,?) ON CONFLICT(owner)
                DO UPDATE SET upto=max(upto,excluded.upto)""",
                (owner, int(q["id"])),
            )
        elif op == "invite":
            fields(q, "label")
            code = secrets.token_urlsafe(18)
            db.execute("DELETE FROM hub_invites WHERE expires<=?", (now,))
            db.execute(
                "INSERT OR REPLACE INTO hub_invites VALUES(?,?,?,?)",
                (owner, label(q["label"]), digest(code), now + 120),
            )
            return dict(invite=code, expires=now + 120)
        elif op == "cancel":
            fields(q, "invite")
            db.execute(
                "DELETE FROM hub_invites WHERE owner=? AND proof=?", (owner, digest(q["invite"]))
            )
        elif op == "browser":
            fields(q, "label")
            return create_node(db, owner, label(q["label"]), "browser", now)
        elif op == "revoke":
            fields(q, "node")
            if not db.execute(
                "DELETE FROM hub_nodes WHERE owner=? AND id=?", (owner, q["node"])
            ).rowcount:
                raise TasteError(404, "设备不存在")
        else:
            raise TasteError(404, "没有该服务")
        return {}


FILES = {
    "/": (STATIC / "index.html", "text/html"),
    "/hub.js": (STATIC / "hub.js", "text/javascript"),
    "/hub.css": (STATIC / "hub.css", "text/css"),
    "/brand.png": (ROOT / "site/assets/scitaste-mascot-cropped.png", "image/png"),
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def reply(self, status, data, mime="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; object-src 'none'; "
            "frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def events(self):
        # Only public announcement numbers go over this stream.
        if not self.server.streams.acquire(False):
            return self.reply(503, {})
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            last = self.headers.get("Last-Event-ID")
            for step in range(60):
                with community.database() as db:
                    current = str(
                        db.execute("SELECT coalesce(max(id),0) FROM hub_news").fetchone()[0]
                    )
                if current != last:
                    self.wfile.write(f"id: {current}\ndata: {current}\n\n".encode())
                    last = current
                elif step % 5 == 0:
                    self.wfile.write(b": alive\n\n")
                self.wfile.flush()
                if self.server.stopping.wait(2):
                    break
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        finally:
            self.server.streams.release()

    def do_GET(self):
        if not self.local():
            return self.reply(403, {})
        if self.path == "/v1/events":
            return self.events()
        if self.path in FILES:
            path, mime = FILES[self.path]
            return self.reply(200, path.read_bytes(), mime)
        match = re.fullmatch(r"/skills/([a-z0-9-]+)\.zip", self.path)
        if match:
            try:
                return self.reply(200, bundle(match[1]), "application/zip")
            except TasteError as e:
                return self.reply(e.status, dict(error=e.message))
        self.reply(404, {})

    def do_POST(self):
        origin = self.headers.get("Origin")
        op = self.path[4:]
        if (
            not self.local()
            or not self.path.startswith("/v1/")
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.reply(403, {})
        if origin != self.server.origin and not (origin is None and op in ("heartbeat", "redeem")):
            return self.reply(403, {})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise TasteError(413, "请求大小无效")
            q = json.loads(self.rfile.read(size))
            if not isinstance(q, dict):
                raise ValueError()
            auth = self.headers.get("Authorization", "")
            token = auth[7:] if auth.startswith("Bearer ") else ""
            result = dispatch(op, q, token)
        except TasteError as e:
            return self.reply(e.status, dict(error=e.message))
        except (ValueError, TypeError, RecursionError):
            return self.reply(400, dict(error="无效请求"))
        except Exception:
            return self.reply(503, dict(error="服务暂不可用"))
        self.reply(200, result)


def server(port, origin=None):
    setup()
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.streams = threading.BoundedSemaphore(32)
    srv.stopping = threading.Event()
    srv.origin = origin or f"http://127.0.0.1:{srv.server_port}"
    return srv


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=18769)
    parser.add_argument("--origin", help="HTTPS origin of a trusted reverse proxy")
    parser.add_argument("--publish", choices=["公告", "版本", "技能"])
    parser.add_argument("--title")
    args = parser.parse_args()
    os.umask(0o077)
    if args.publish:
        setup()
        publish(args.publish, args.title)
    else:
        if args.origin and not re.fullmatch(r"https://[a-zA-Z0-9.-]+(:[0-9]+)?", args.origin):
            parser.error("需要 HTTPS 域名")
        with server(args.port, args.origin) as service:
            print(service.origin, flush=True)
            service.serve_forever()
