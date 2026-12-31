"""Single-user development server. Loopback by default."""

import argparse
import asyncio
import base64
import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from agents import Agent, ProtocolError


def images(raw):
    if not raw:
        return ()
    urls = raw.split("|")
    if len(urls) > 6 or len(raw) > 2400000:
        raise ValueError("最多六张图片，请减少图片或缩小尺寸")
    for url in urls:
        if not url.startswith("data:image/jpeg;base64,"):
            raise ValueError()
        data = base64.b64decode(url.split(",", 1)[1], validate=True)
        if not data.startswith(b"\xff\xd8\xff") or not data.endswith(b"\xff\xd9"):
            raise ValueError()
    return tuple(urls)


WEB = Path(__file__).parent / "web"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
    "/icon.png": ("icon.png", "image/png"),
    "/app.webmanifest": ("app.webmanifest", "application/manifest+json"),
}


class Transcript:
    """A bounded, in-memory view of completed turns in one browser conversation."""

    def __init__(self):
        self.lock = threading.Lock()
        self.version = 0
        self.turns = []
        self.receiver = ""
        self.trimmed = False

    def snapshot(self, known=None):
        result = {"version": self.version}
        if known != self.version:
            result.update(turns=self.turns.copy(), receiver=self.receiver, trimmed=self.trimmed)
        return result

    def append(self, question, answer, author, shared):
        self.receiver = author if shared else ""
        if len(question) + len(answer) > 250000:
            answer = answer[:240000] + "（超长回复已截断）"
            self.trimmed = True
        self.turns.append([question, answer, author])
        while len(self.turns) > 50 or sum(len(q) + len(a) for q, a, _ in self.turns) > 250000:
            self.turns.pop(0)
            self.trimmed = True
        self.version += 1

    def clear(self):
        self.version += 1
        self.turns.clear()
        self.receiver = ""
        self.trimmed = False


class Handler(BaseHTTPRequestHandler):
    timeout = 12

    def log_message(self, *args):
        pass

    def reply(self, code, body, mime="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if hasattr(self.server, "ticket") or self.path not in ASSETS:
            return self.reply(404, {})
        name, mime = ASSETS[self.path]
        self.reply(200, (WEB / name).read_bytes(), mime)

    def do_POST(self):
        s = self.server
        auth = self.headers.get("Authorization", "").encode()
        if self.path == "/probe" and hasattr(s, "ticket"):
            return self.reply(200, {})
        if self.path == "/pair" and hasattr(s, "ticket"):
            if s.ticket.consume(auth):
                return self.reply(200, {"key": s.auth[7:].decode(), "agents": list(s.agents)})
            return self.reply(401, {})
        if not secrets.compare_digest(auth, s.auth):
            return self.reply(401, {"error": "连接码不正确或已过期"})
        if self.path == "/features":
            import features

            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1000000:
                    raise ValueError("请求无效")
                return self.reply(200, features.station(json.loads(self.rfile.read(size))))
            except ValueError as exc:
                return self.reply(400, {"error": str(exc)[:120]})
            except Exception:
                return self.reply(503, {"error": "社区暂不可用"})
        if self.path == "/agents":
            return self.reply(200, list(s.agents))
        if self.path not in ("/ask", "/shared", "/reset", "/models", "/progress", "/history"):
            return self.reply(404, {})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2500000:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
            sync = self.path == "/history" or "version" in data
            log = None
            if sync:
                if not hasattr(s, "transcripts"):
                    return self.reply(404, {})
                slot = data["slot"]
                log = s.transcripts[slot]
                version = data.get("version")
                if self.path == "/history":
                    if not log.lock.acquire(False):
                        return self.reply(200, {"busy": True})
                    try:
                        snapshot = log.snapshot(version)
                    finally:
                        log.lock.release()
                    return self.reply(200, snapshot)
                if type(version) is not int or self.path not in ("/ask", "/shared", "/reset"):
                    raise ValueError
                if self.path == "/reset" and slot == "shared":
                    if not log.lock.acquire(False):
                        return self.conflict()
                    try:
                        if version != log.version:
                            return self.conflict()
                        log.clear()
                        return self.reply(200, log.snapshot())
                    finally:
                        log.lock.release()
            name = data["agent"]
            agent = s.agents[name]
            if self.path == "/progress":
                return self.reply(200, dict(progress=agent.progress))
            model = data.get("model", "")
            effort = data.get("effort", "")
            raw = data.get("pictures", "")
            if not all(isinstance(x, str) for x in (raw, model, effort)) or (effort and not model):
                raise ValueError
            shared = self.path == "/shared"
            if sync:
                if shared:
                    question = data["question"]
                    if (
                        slot not in ("codex", "qwen", "shared")
                        or not isinstance(question, str)
                        or not question.strip()
                        or len(question) > 8000
                        or not isinstance(data["text"], str)
                        or not data["text"].endswith(question)
                    ):
                        raise ValueError
                elif slot != name:
                    raise ValueError
            elif self.path in ("/ask", "/reset") and hasattr(s, "transcripts"):
                log = s.transcripts.get(name)
            if shared:
                if (
                    name not in ("codex", "qwen")
                    or not {"codex", "qwen"}.issubset(s.agents)
                    or data.get("consent") != name
                    or raw
                ):
                    raise ValueError
                agent = agent.fresh()
            if (model or raw) and agent.kind != "codex":
                raise ValueError
            pictures = images(raw)
            text = data.get("text", "")
            if (
                not isinstance(text, str)
                or len(text) > (64000 if shared else 8000)
                or ((shared or self.path == "/ask") and not text.strip())
            ):
                raise ValueError
        except (KeyError, ValueError, TypeError, RecursionError):
            return self.reply(400, {"error": "请检查平台和输入长度"})
        if not s.locks[name].acquire(False):
            return self.reply(409, {"error": "当前助手仍在处理上一条消息"})
        locked = False
        try:
            if log is not None:
                locked = log.lock.acquire(False)
                if not locked or (sync and version != log.version):
                    return self.conflict()
                if not shared and log.receiver and self.path != "/reset":
                    return self.conflict()
            if self.path == "/reset":
                asyncio.run_coroutine_threadsafe(agent.close(), s.loop).result()
                if log is not None:
                    log.clear()
                if sync:
                    return self.reply(200, log.snapshot())
                return self.reply(200, {})
            agent.progress = ""
            task = (
                agent.models()
                if self.path == "/models"
                else agent.ask(text, model, effort, pictures)
            )
            future = asyncio.run_coroutine_threadsafe(asyncio.wait_for(task, 180), s.loop)
            try:
                answer = future.result()
            except Exception as exc:
                if not shared:
                    asyncio.run_coroutine_threadsafe(agent.close(), s.loop).result()
                reason = str(exc) if isinstance(exc, ProtocolError) else "没有收到完整回复"
                return self.reply(
                    502, {"error": reason + "。连接已重置，请先核对执行结果，不会自动重发。"}
                )
            if self.path == "/models":
                return self.reply(200, dict(models=answer))
            answer = answer or "本轮无文本回复"
            if log is not None:
                log.append(question if shared else text, answer, name, shared)
            if sync:
                return self.reply(200, log.snapshot())
            self.reply(200, {"text": answer})
        finally:
            if locked:
                log.lock.release()
            agent.progress = ""
            try:
                if shared:
                    asyncio.run_coroutine_threadsafe(agent.close(), s.loop).result()
            finally:
                s.locks[name].release()

    def conflict(self):
        return self.reply(409, {"error": "另一端已更新或正在回复，请同步后核对。"})


def create(port, agents, bind="127.0.0.1"):
    server = ThreadingHTTPServer((bind, port), Handler)
    server.agents = agents
    server.auth = ("Bearer " + secrets.token_urlsafe(24)).encode()
    server.locks = {name: threading.Lock() for name in agents}
    server.transcripts = {name: Transcript() for name in agents}
    if {"codex", "qwen"}.issubset(agents):
        server.transcripts["shared"] = Transcript()
    server.loop = asyncio.new_event_loop()
    server.worker = threading.Thread(target=server.loop.run_forever, daemon=True)
    server.worker.start()
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    providers = parser.add_mutually_exclusive_group()
    providers.add_argument(
        "--workbench-qwen",
        action="store_true",
        help="Use this checkout's enabled desktop Qwen configuration",
    )
    providers.add_argument(
        "--qwen", type=Path, metavar="ROOT", help="Dedicated Qwen Code installation and profile"
    )
    parser.add_argument("--codex", action="store_true")
    parser.add_argument("--acp", type=json.loads, help="JSON argv for a trusted ACP v1 agent")
    parser.add_argument("--workspace", type=Path)
    parser.add_argument(
        "--android", metavar="IP", help="enable pinned TLS and advertise this IPv4 address"
    )
    parser.add_argument(
        "--bind", default="127.0.0.1", help="explicit local interface for Android mode"
    )
    parser.add_argument(
        "--pair",
        action="store_true",
        help="show a one-use QR and listen on available private IPv4 and IPv6 interfaces",
    )
    args = parser.parse_args()
    if args.pair and (args.android or args.bind != "127.0.0.1"):
        parser.error("--pair automatically selects interfaces")
    if args.bind != "127.0.0.1":
        import ipaddress

        ip = ipaddress.IPv4Address(args.bind)
        if (
            not args.android
            or not ip.is_private
            or ip.is_unspecified
            or ip.is_multicast
            or ip.is_reserved
        ):
            parser.error("Android mode requires a specific private interface")
    agents = {"demo": Agent("demo", [], ".")}
    if (args.codex or args.qwen or args.workbench_qwen or args.acp is not None) and not (
        args.workspace and args.workspace.is_dir()
    ):
        parser.error("Select a dedicated directory with --workspace")
    if args.codex:
        agents["codex"] = Agent("codex", ["codex", "app-server"], args.workspace)
    if args.workbench_qwen:
        import sys
        from qwen import StationQwen

        clients = Path(__file__).resolve().parent.parent
        if not Path(__file__).is_file() or not (clients / "station_tools.py").is_file():
            parser.error("请从完整源码目录启动 clients/mobile/server.py")
        sys.path.insert(0, str(clients))
        from station_tools import Tools

        try:
            agents["qwen"] = StationQwen(Tools(clients / ".local" / "workbench"), args.workspace)
        except Exception:
            parser.error("无法启用工作站的 Qwen Code，请检查 AI 工具配置、安装和独立工作目录")
    if args.qwen:
        from qwen import QwenAgent

        try:
            agents["qwen"] = QwenAgent(args.qwen, args.workspace)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    if args.acp is not None:
        if (
            not isinstance(args.acp, list)
            or not args.acp
            or not all(isinstance(x, str) for x in args.acp)
        ):
            parser.error("Expected a nonempty array of strings")
        agents["acp"] = Agent("acp", args.acp, args.workspace)
    if args.pair:
        from pairing import serve

        serve(agents, args.port, Handler)
        raise SystemExit
    with create(args.port, agents, args.bind) as server:
        if args.android:
            from android_pair import enable_tls

            print(enable_tls(server, args.android), flush=True)
        else:
            print(
                "http://127.0.0.1:" + str(server.server_port),
                "连接码",
                server.auth[7:].decode(),
                flush=True,
            )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            for agent in agents.values():
                asyncio.run_coroutine_threadsafe(agent.close(), server.loop).result()
            server.loop.call_soon_threadsafe(server.loop.stop)
            server.worker.join()
            server.loop.close()
