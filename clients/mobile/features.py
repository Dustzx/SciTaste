"""Community features. Only the trusted server chooses the voter and review status."""

import argparse
import base64
import struct
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time

ROOT = Path(os.environ.get("SCITASTE_BOARD_DIR", Path.home() / ".local/share/scitaste-open"))
STATES = ("征集中", "评审中", "已合并", "暂缓")
TARGETS = ("双端", "Open", "原版", "工作站")
PR = re.compile(r"https://github\.com/[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+/pull/[1-9][0-9]{0,11}")


def text(value, size, required=True):
    if not isinstance(value, str) or len(value) > size or (required and not value.strip()):
        raise ValueError("请检查必填项和字数")
    return value.strip()


def pull(value):
    value = text(value, 240)
    if not PR.fullmatch(value) or "/.." in value or "/./" in value:
        raise ValueError("请输入完整的 GitHub PR 链接")
    return value


@contextlib.contextmanager
def database():
    ROOT.mkdir(parents=True, mode=0o700, exist_ok=True)
    with contextlib.closing(sqlite3.connect(ROOT / "features.sqlite", timeout=4)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS features(
         id INTEGER PRIMARY KEY,owner TEXT NOT NULL,author TEXT NOT NULL,
         title TEXT NOT NULL,body TEXT NOT NULL,target TEXT NOT NULL,
         created INTEGER NOT NULL,status TEXT DEFAULT '征集中',note TEXT DEFAULT '',
         request TEXT NOT NULL,UNIQUE(owner,request));
        CREATE TABLE IF NOT EXISTS photos(
         feature INTEGER REFERENCES features(id),position INTEGER NOT NULL,data BLOB NOT NULL,
         PRIMARY KEY(feature,position));
        CREATE TABLE IF NOT EXISTS votes(
         feature INTEGER REFERENCES features(id),voter TEXT NOT NULL,
         PRIMARY KEY(feature,voter));
        CREATE TABLE IF NOT EXISTS contributions(
         feature INTEGER REFERENCES features(id),author TEXT NOT NULL,
         url TEXT NOT NULL,PRIMARY KEY(feature,url));
        CREATE TABLE IF NOT EXISTS members(digest TEXT PRIMARY KEY,name TEXT UNIQUE NOT NULL);
        """)
        with db:
            db.execute("BEGIN IMMEDIATE")
            yield db


def decode_photos(images):
    if not isinstance(images, list) or len(images) > 3:
        raise ValueError("最多三张图片")
    result = []
    for data in images:
        if not isinstance(data, str) or len(data) > 300000:
            raise ValueError("图片过大")
        blob = base64.b64decode(data, validate=True)
        # Only the single lossy VP8 chunk produced by the client. No metadata or animation.
        if (
            len(blob) < 32
            or blob[:4] != b"RIFF"
            or blob[8:16] != b"WEBPVP8 "
            or int.from_bytes(blob[4:8], "little") != len(blob) - 8
            or blob[23:26] != b"\x9d\x01\x2a"
        ):
            raise ValueError("需要静态 WebP 图片")
        n = int.from_bytes(blob[16:20], "little")
        if n + (n % 2) != len(blob) - 20 or not all(
            0 < i <= 1440 for i in struct.unpack("<HH", blob[26:30])
        ):
            raise ValueError("图片尺寸或格式异常")
        result.append(blob)
    return result


def board(query, actor="", author=""):
    op = query.get("action", "list")
    with database() as db:
        if op == "image":
            fid = query.get("id")
            index = query.get("index")
            if (
                type(fid) is not int
                or not 0 < fid < 2**53
                or type(index) is not int
                or not 0 <= index < 3
            ):
                raise ValueError("图片不存在")
            row = db.execute(
                "SELECT data FROM photos WHERE feature=? AND position=?", (fid, index)
            ).fetchone()
            if not row:
                raise ValueError("图片不存在")
            return dict(image=base64.b64encode(row[0]).decode())
        if op != "list":
            if not actor:
                raise ValueError("请先登录社区")
            author = text(author, 64)
            if op == "create":
                title = text(query.get("title"), 56)
                body = text(query.get("body"), 1000)
                target = query.get("target")
                if target not in TARGETS:
                    raise ValueError("请选择适用版本")
                req = text(query.get("nonce"), 64)
                pr = pull(query["pr"]) if query.get("pr") else ""
                photos = decode_photos(query.get("photos", []))
                old = db.execute(
                    "SELECT * FROM features WHERE owner=? AND request=?", (actor, req)
                ).fetchone()
                if not old:
                    cur = db.execute(
                        "INSERT INTO features(owner,author,title,body,target,created,request) VALUES(?,?,?,?,?,?,?)",
                        (actor, author, title, body, target, int(time.time()), req),
                    )
                    db.executemany(
                        "INSERT INTO photos VALUES(?,?,?)",
                        [(cur.lastrowid, k, v) for k, v in enumerate(photos)],
                    )
                    if pr:
                        db.execute(
                            "INSERT INTO contributions VALUES(?,?,?)", (cur.lastrowid, author, pr)
                        )
                elif (title, body, target) != (old["title"], old["body"], old["target"]):
                    raise ValueError("提交编号已使用，请刷新")
            elif op in ("vote", "link"):
                fid = query.get("id")
                if type(fid) is not int or not 0 < fid < 2**53:
                    raise ValueError("无效提案")
                row = db.execute("SELECT status FROM features WHERE id=?", (fid,)).fetchone()
                if not row or row[0] == "已合并":
                    raise ValueError("提案已结束或不存在")
                if op == "vote":
                    yes = query.get("support")
                    if type(yes) is not bool:
                        raise ValueError("无效投票")
                    db.execute(
                        "INSERT OR IGNORE INTO votes VALUES(?,?)"
                        if yes
                        else "DELETE FROM votes WHERE feature=? AND voter=?",
                        (fid, actor),
                    )
                else:
                    url = pull(query.get("pr"))
                    db.execute(
                        "INSERT OR IGNORE INTO contributions VALUES(?,?,?)", (fid, author, url)
                    )
            else:
                raise ValueError("不支持此操作")
        order = "f.id DESC" if query.get("order") == "new" else "score DESC,f.id DESC"
        page = query.get("page", 0)
        if type(page) is not int or not 0 <= page < 100000:
            raise ValueError("页码无效")
        rows = db.execute(
            """SELECT f.id,f.title,f.body,f.author,f.target,f.created,f.status,f.note,
                     count(v.voter) score,max(case when v.voter=? then 1 else 0 end) mine
                     FROM features f LEFT JOIN votes v ON f.id=v.feature
                     GROUP BY f.id ORDER BY """
            + order
            + " LIMIT 21 OFFSET ?",
            (actor, page * 20),
        ).fetchall()
        items = []
        for r in rows[:20]:
            item = dict(r)
            item["photos"] = db.execute(
                "SELECT count(*) FROM photos WHERE feature=?", (r["id"],)
            ).fetchone()[0]
            item["prs"] = [
                dict(x)
                for x in db.execute(
                    "SELECT url,author FROM contributions WHERE feature=? ORDER BY rowid DESC LIMIT 10",
                    (r["id"],),
                )
            ]
            items.append(item)
        return dict(items=items, more=len(rows) > 20, member=author if actor else "", page=page)


def review(fid, state, note):
    if state not in STATES:
        raise ValueError("无效状态")
    with database() as db:
        if (
            state == "已合并"
            and not db.execute("SELECT 1 FROM contributions WHERE feature=?", (fid,)).fetchone()
        ):
            raise ValueError("需要先关联 PR")
        if not db.execute(
            "UPDATE features SET status=?,note=? WHERE id=?", (state, text(note, 300), fid)
        ).rowcount:
            raise ValueError("无效提案")


def register(name):
    token = secrets.token_urlsafe(32)
    with database() as db:
        db.execute(
            "INSERT INTO members VALUES(?,?)",
            (hashlib.sha256(token.encode()).hexdigest(), text(name, 40)),
        )
    return token


def member(query, token):
    digest = hashlib.sha256(token.encode()).hexdigest()
    with database() as db:
        user = db.execute("SELECT name FROM members WHERE digest=?", (digest,)).fetchone()
    if not user:
        raise ValueError("社区邀请凭据无效")
    return board(query, "member:" + digest, user[0])


def station(query):
    # Optional shared board uses a dedicated membership, never the agent credential.
    url = os.environ.get("SCITASTE_BOARD_URL")
    if url:
        import http.client
        from urllib.parse import urlsplit

        u = urlsplit(url)
        token = os.environ.get("SCITASTE_BOARD_TOKEN", "")
        if u.scheme != "https" or not u.hostname or u.username or not token:
            raise ValueError("请检查社区服务配置")
        with contextlib.closing(
            http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=8)
        ) as c:
            c.request(
                "POST",
                u.path or "/features",
                json.dumps(query),
                {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
            )
            res = c.getresponse()
            data = json.loads(res.read(1500000))
            if res.status != 200:
                raise ValueError(data.get("error", "社区服务未连接"))
            return data
    return board(query, "local:station", "工作站用户")


def serve(port):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            try:
                size = int(self.headers.get("Content-Length", "0"))
                auth = self.headers.get("Authorization", "")
                if (
                    self.path != "/features"
                    or not 0 < size <= 1000000
                    or not auth.startswith("Bearer ")
                ):
                    raise ValueError("请求无效")
                data = member(json.loads(self.rfile.read(size)), auth[7:])
                status = 200
            except (ValueError, TypeError, AttributeError, RecursionError) as e:
                data = {"error": str(e) if type(e) is ValueError else "请求无效"}
                status = 400
            raw = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("invite").add_argument("name")
    commands.add_parser("serve").add_argument("--port", type=int, default=8991)
    commands.add_parser("rank")
    r = commands.add_parser("review")
    r.add_argument("id", type=int)
    r.add_argument("status", choices=STATES)
    r.add_argument("note")
    args = parser.parse_args()
    if args.command == "invite":
        print(register(args.name))
    if args.command == "serve":
        serve(args.port)
    if args.command == "rank":
        print(json.dumps(board({}), ensure_ascii=False, indent=2))
    if args.command == "review":
        review(args.id, args.status, args.note)
