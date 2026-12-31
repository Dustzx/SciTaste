"""Local authorization for browser pairings. No AI credentials or network transport."""

import hashlib
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import time
from contextlib import closing, contextmanager

READ = frozenset(("access", "tools", "list", "history", "logout"))
CHAT = READ | {"send", "stop", "status", "models"}
LIFETIME = 8 * 3600


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


class Access:
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        info = self.root.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise PermissionError("工作台授权目录权限异常")
        self.path = self.root / "access.sqlite"
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        os.close(fd)
        info = self.path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise PermissionError("工作台授权文件权限异常")
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK(id=1), mode TEXT NOT NULL CHECK(mode IN ('local','private')));
            INSERT OR IGNORE INTO settings VALUES (1,'local');
            CREATE TABLE IF NOT EXISTS ticket (
                id INTEGER PRIMARY KEY CHECK(id=1), proof TEXT NOT NULL, scope TEXT NOT NULL,
                kind TEXT NOT NULL, issued INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS handoffs (
                request TEXT PRIMARY KEY, proof TEXT UNIQUE NOT NULL, issued INTEGER NOT NULL,
                approved INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS grants (
                id TEXT PRIMARY KEY, proof TEXT UNIQUE NOT NULL, scope TEXT NOT NULL,
                kind TEXT NOT NULL, issued INTEGER NOT NULL, expires INTEGER NOT NULL);
            """)

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(str(self.path), timeout=3)) as db, db:
            db.row_factory = sqlite3.Row
            yield db

    def mode(self):
        with self.connect() as db:
            return db.execute("SELECT mode FROM settings").fetchone()[0]

    def configure(self, mode):
        if mode not in ("local", "private"):
            raise ValueError("当前仅支持 local 和 private，云协同尚未启用")
        with self.connect() as db:
            db.execute("UPDATE settings SET mode=?", (mode,))
            if mode == "local":
                db.execute("DELETE FROM handoffs")
                db.execute("DELETE FROM ticket WHERE kind='private'")
                db.execute("DELETE FROM grants WHERE kind='private'")

    def issue(self, kind="local", scope=None):
        if scope is None:
            scope = "read" if kind == "private" else "chat"
        if kind not in ("local", "private") or scope not in ("read", "chat"):
            raise ValueError("未知配对类型或权限")
        code = secrets.token_urlsafe(18)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if (
                kind == "private"
                and db.execute("SELECT mode FROM settings").fetchone()[0] != "private"
            ):
                raise ValueError("请先在本机启用 private 模式")
            db.execute(
                "INSERT OR REPLACE INTO ticket VALUES(1,?,?,?,?)",
                (digest(code), scope, kind, int(time.time())),
            )
        return code

    def pending(self, code):
        with self.connect() as db:
            row = db.execute("SELECT proof,issued FROM ticket WHERE id=1").fetchone()
            return bool(
                row
                and 0 <= time.time() - row["issued"] < 120
                and secrets.compare_digest(row["proof"], digest(code))
            )

    def begin(self, request):
        """The browser secret travels only on the private workbench connection."""
        if not re.fullmatch("[0-9a-f]{32}", request):
            raise ValueError("无效的连接请求")
        now = int(time.time())
        code = secrets.token_urlsafe(32)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT mode FROM settings").fetchone()[0] != "private":
                raise ValueError("未启用私有工作站")
            db.execute("DELETE FROM handoffs WHERE issued<=?", (now - 120,))
            if db.execute("SELECT count(*) FROM handoffs").fetchone()[0] >= 16:
                raise ValueError("请求过多")
            db.execute(
                "INSERT INTO handoffs(request,proof,issued) VALUES(?,?,?)",
                (request, digest(code), now),
            )
        return dict(code=code, check=digest(code)[:8])

    def challenge(self, request):
        with self.connect() as db:
            row = db.execute(
                "SELECT proof,issued FROM handoffs WHERE request=? AND approved=0", (request,)
            ).fetchone()
            return row["proof"][:8] if row and 0 <= time.time() - row["issued"] < 120 else None

    def decide(self, request, check, approve):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT proof,issued FROM handoffs WHERE request=? AND approved=0", (request,)
            ).fetchone()
            if not row or not 0 <= time.time() - row["issued"] < 120 or row["proof"][:8] != check:
                return False
            if approve:
                db.execute("UPDATE handoffs SET approved=1 WHERE request=?", (request,))
            else:
                db.execute("DELETE FROM handoffs WHERE request=?", (request,))
            return True

    def redeem(self, code, request=None):
        now = int(time.time())
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if request is not None:
                item = db.execute(
                    "SELECT * FROM handoffs WHERE request=? AND proof=?", (request, digest(code))
                ).fetchone()
                if not item or not 0 <= now - item["issued"] < 120:
                    raise PermissionError()
                if not item["approved"]:
                    return None
                db.execute("DELETE FROM handoffs WHERE request=?", (request,))
                row = dict(item, scope="chat", kind="private")
            else:
                row = db.execute("SELECT * FROM ticket WHERE id=1").fetchone()
            if (
                not row
                or not 0 <= now - row["issued"] < 120
                or not secrets.compare_digest(row["proof"], digest(code))
            ):
                return None
            if request is None:
                db.execute("DELETE FROM ticket")
            db.execute("DELETE FROM grants WHERE expires<=?", (now,))
            token = secrets.token_urlsafe(32)
            db.execute(
                "INSERT INTO grants VALUES(?,?,?,?,?,?)",
                (
                    secrets.token_hex(8),
                    digest(token),
                    row["scope"],
                    row["kind"],
                    now,
                    now + LIFETIME,
                ),
            )
            return token

    def authorize(self, token, op):
        now = int(time.time())
        with self.connect() as db:
            row = db.execute(
                "SELECT id,scope,kind,expires FROM grants WHERE proof=? AND issued<=? AND expires>?",
                (digest(token), now, now),
            ).fetchone()
            if not row:
                raise PermissionError()
            allowed = {"read": READ, "chat": CHAT}.get(row["scope"], ())
            if op not in allowed:
                raise ScopeError()
            return dict(row)

    def grants(self):
        with self.connect() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT id,kind,scope,expires FROM grants WHERE expires>? ORDER BY issued DESC",
                    (int(time.time()),),
                )
            ]

    def revoke(self, grant):
        with self.connect() as db:
            return db.execute("DELETE FROM grants WHERE id=?", (grant,)).rowcount == 1

    def reset(self):
        # Session tokens only exist in the running service. Don't list stale pairings after restart.
        with self.connect() as db:
            db.execute("DELETE FROM handoffs")
            db.execute("DELETE FROM grants")


class ScopeError(Exception):
    pass
