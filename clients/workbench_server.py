#!/usr/bin/python3 -I
"""Loopback workbench. No browser-supplied paths, commands or account overrides."""

import json
import base64
import hashlib
from pathlib import Path
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
from station_access import Access, ScopeError, LIFETIME
import desktop_accounts
import desktop_chat as chat

STATIC = Path(__file__).resolve().parent / "workbench"
HOME = STATIC.parent / ".local" / "workbench"
URL = "http://127.0.0.1:18768/"


def issue():
    return Access(HOME).issue()


class BrowserSession(chat.Session):
    def policy(self, turn=False):
        return dict(super().policy(turn), approvalPolicy="never")


class Codex:
    title = "Codex"
    capabilities = ["history", "resume", "stop", "pictures", "models"]

    def account(self):
        return chat.selected()

    def threads(self):
        return desktop_accounts.chats()

    def directory(self, tid):
        if not tid:
            path = HOME / "workspace"
            chat.accounts.private(path, True)
            return str(path)
        for key, _, cwd, _ in self.threads():
            if key == tid:
                return cwd
        raise chat.ChatError("会话已移出最近列表，请刷新")

    def session(self, account, notify):
        return BrowserSession(account, notify)


def images(raw):
    if not raw:
        return ()
    urls = raw.split("|")
    if len(urls) > 6 or len(raw) > 2400000:
        raise chat.ChatError("最多六张图片，请减少图片或缩小尺寸")
    for url in urls:
        if not url.startswith("data:image/jpeg;base64,"):
            raise ValueError()
        data = base64.b64decode(url.split(",", 1)[1], validate=True)
        if not data.startswith(b"\xff\xd8\xff") or not data.endswith(b"\xff\xd9"):
            raise ValueError()
    return tuple(urls)


class Job:
    def __init__(self, provider, account, tid, cwd, base, text):
        self.lock = threading.Lock()
        self.session = provider.session(account, self.event)
        self.args = tid, cwd, base, text
        self.data = dict(
            id=tid, turn="", running=True, partial="", error="", answer="", account=account
        )

    def event(self, key, value):
        if key == "request":
            # No desktop approvals or interactive prompts in the browser.
            self.session.send(
                dict(id=value[0], error=dict(code=-32601, message="Unavailable in browser"))
            )
            return
        if key == "progress":
            with self.lock:
                self.data["progress"] = next(
                    (text[:1200] for role, text in reversed(value) if role == "progress"), ""
                )
            return
        field = {"thread": "id", "accepted": "turn", "partial": "partial", "reply": "answer"}.get(
            key
        )
        if field:
            with self.lock:
                self.data[field] = value[:100000]

    def run(self):
        error = ""
        try:
            with self.session as s:
                s.chat(*self.args)
        except chat.ChatError as exc:
            error = str(exc)
        except Exception:
            error = "无法确认结果，请核对历史。没有自动重发。"
        finally:
            with self.lock:
                self.data.update(error=error, running=False)
                self.args = self.session = None


class Workbench:
    def __init__(self, providers=None):
        self.providers = providers or {"codex": Codex()}
        self.lock = threading.Lock()
        self.access = Access(HOME)
        self.sessions = {}
        self.jobs = {}

    def pair(self, code):
        with self.lock:
            token = self.access.redeem(code)
            if token:
                grant = self.access.authorize(token, "access")
                self.sessions[grant["id"]] = time.monotonic() + LIFETIME
            return token

    def dispatch(self, token, q):
        op = q["op"]
        grant = self.access.authorize(token, op)
        client = grant["id"]
        with self.lock:
            now = time.monotonic()
            self.sessions = {t: e for t, e in self.sessions.items() if e > now}
            if client not in self.sessions:
                raise PermissionError()
            if op == "logout":
                self.access.revoke(client)
                del self.sessions[client]
            for key, job in list(self.jobs.items()):
                if key[0] not in self.sessions and not job.data["running"]:
                    del self.jobs[key]
        if op == "logout":
            return {}
        if op == "access":
            return dict(mode=self.access.mode(), pairing=grant, cloud=False)
        result = self.operation(token, client, q, op)
        # A long history read may have overlapped a withdrawal.
        self.access.authorize(token, op)
        return result

    def operation(self, token, client, q, op):
        if op == "tools":
            return dict(
                tools=[
                    dict(id=k, title=v.title, capabilities=v.capabilities)
                    for k, v in self.providers.items()
                ]
            )
        tool = q["tool"]
        provider = self.providers[tool]
        if op == "models":
            account = provider.account()
            if not account or q.get("account") != account:
                raise chat.ChatError("账号已变化，请刷新")
            with provider.session(account, lambda *_: None) as session:
                return dict(models=session.models())
        if op == "list":
            return dict(
                account=provider.account(),
                threads=[
                    dict(id=i, title=t[:120], updated=stamp)
                    for i, t, _, stamp in provider.threads()
                ],
            )
        signature = hashlib.sha256(json.dumps(q, sort_keys=True).encode()).digest()
        request = q.get("request", "")
        key = client, tool, request
        if op in ("send", "status", "stop"):
            if not 16 <= len(request) <= 64:
                raise ValueError()
            with self.lock:
                job = self.jobs.get(key)
                if job:
                    with job.lock:
                        if op == "send" and signature != job.signature:
                            raise chat.ChatError("请求内容已变化，请核对原会话")
                        if op == "stop" and job.session:
                            job.session.stop.set()
                        return job.data.copy()
                if op != "send":
                    raise chat.ChatError("未找到发送记录，请核对历史")
        tid = q["id"]
        cwd = provider.directory(tid)
        account = provider.account()
        if op == "history" and tid:
            with provider.session(account, lambda *_: None) as session:
                messages, cursor, base = session.history(tid, cwd, q.get("cursor", ""))
                return dict(messages=messages, cursor=cursor, base=base)
        if op != "send" or not q["text"].strip() or len(q["text"]) > 64000:
            raise ValueError()
        if not account or q["account"] != account:
            raise chat.ChatError("默认账号有变化，请刷新后再发送")
        with self.lock:
            if key in self.jobs:
                if self.jobs[key].signature != signature:
                    raise chat.ChatError("请求内容已变化，请核对原会话")
                with self.jobs[key].lock:
                    return self.jobs[key].data.copy()
            if any(j.data["running"] for j in self.jobs.values()):
                raise chat.ChatError("工作台有回复正在进行，请稍后再试")
            if sum(k[0] == client for k in self.jobs) >= 128:
                raise chat.ChatError("请重新配对后继续")
            self.access.authorize(token, "send")
            job = Job(provider, account, tid, cwd, q["base"], q["text"])
            job.session.model = q.get("model", "")
            job.session.effort = q.get("effort", "")
            if job.session.effort and not job.session.model:
                raise ValueError()
            job.session.pictures = images(q.get("pictures", ""))
            job.signature = signature
            self.jobs[key] = job
            state = job.data.copy()
            threading.Thread(target=job.run, daemon=True).start()
            return state


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def reply(self, status, body, mime="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'",
        )
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        return self.headers.get("Host") == "127.0.0.1:" + str(self.server.server_port)

    def do_GET(self):
        files = {
            "/": ("index.html", "text/html"),
            "/app.js": ("app.js", "text/javascript"),
            "/style.css": ("style.css", "text/css"),
            "/brand.png": ("brand.png", "image/png"),
        }
        if not self.local() or self.path not in files:
            return self.reply(404, {})
        name, mime = files[self.path]
        self.reply(200, (STATIC / name).read_bytes(), mime)

    def do_POST(self):
        if (
            not self.local()
            or self.path != "/api"
            or self.headers.get("Origin") != "http://" + self.headers["Host"]
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.reply(403, {})
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 2800000:
                raise ValueError()
            q = json.loads(self.rfile.read(size))
            if type(q) is not dict or any(type(v) is not str for v in q.values()):
                raise ValueError()
            if q["op"] == "pair":
                token = self.server.app.pair(q["code"])
                if not token:
                    raise PermissionError()
                data = dict(token=token)
            else:
                data = self.server.app.dispatch(self.headers.get("X-Session", ""), q)
        except ScopeError:
            return self.reply(403, dict(error="该配对只允许查看对话"))
        except PermissionError:
            return self.reply(401, dict(error="配对码无效或已过期，请在工作站重新获取"))
        except chat.ChatError as exc:
            return self.reply(409, dict(error=str(exc)))
        except Exception:
            return self.reply(400, dict(error="请求无法完成，请检查账号和连接"))
        self.reply(200, data)


def server(port=18768, providers=None):
    chat.accounts.private(HOME, True)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    httpd.app = Workbench(providers)
    httpd.app.access.reset()
    return httpd


if __name__ == "__main__":
    import sys
    from station_cli import main

    main(HOME, server)
