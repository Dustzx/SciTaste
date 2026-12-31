"""Single-user development server. Loopback by default."""

import argparse
import asyncio
import base64
import json
import secrets
import threading
import time
import sqlite3
import re
import sys
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from desk import Desk, Invalid, Island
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


class Archive:
    """Private local archive. Hold the profile exclusively for the station lifetime."""

    def __init__(self, profile, workspace):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", profile):
            raise ValueError("记录名称请使用 1–48 位英文字母、数字、下划线或短横线")
        root = Path.home() / ".scitaste-history"
        root.mkdir(mode=0o700, exist_ok=True)
        if root.is_symlink() or (sys.platform != "win32" and root.stat().st_mode & 0o077):
            raise ValueError("请检查本地记录目录的私有权限")
        scope = str(workspace.resolve()) if workspace else "demo"
        db = root / (hashlib.sha256((profile + "\0" + scope).encode()).hexdigest() + ".sqlite")
        if db.is_symlink():
            raise ValueError("记录文件不能是链接")
        self.guard = threading.Lock()
        self.connection = sqlite3.connect(db, timeout=0, check_same_thread=False)
        try:
            with self.connection as c:
                c.execute("PRAGMA locking_mode=EXCLUSIVE")
                c.execute("PRAGMA secure_delete=ON")
                c.execute("BEGIN EXCLUSIVE")
                c.execute(
                    "CREATE TABLE IF NOT EXISTS history(slot TEXT PRIMARY KEY, data TEXT NOT NULL)"
                )
        except Exception:
            self.close()
            raise

    def close(self):
        self.connection.close()

    def read(self, slot):
        with self.guard:
            row = self.connection.execute(
                "SELECT data FROM history WHERE slot=?", (slot,)
            ).fetchone()
            return json.loads(row[0]) if row else None

    def save(self, slot, snapshot):
        with self.guard, self.connection as c:
            c.execute("INSERT OR REPLACE INTO history VALUES(?,?)", (slot, json.dumps(snapshot)))


def announce(origin, archive, call, prompt):
    """Publish only presence. A hub session never grants access to chat."""
    from urllib.error import HTTPError

    slot = "presence:" + origin
    device = archive.read(slot)
    if not device:
        ticket = prompt("输入本人服务中心的工作站登记码 ").strip()
        data = call(origin, "redeem", {"invite": ticket})
        device = {"node": data["node"], "key": data["key"]}
        archive.save(slot, device)

    def pulse():
        try:
            call(origin, "heartbeat", {"node": device["node"], "protocol": "1"}, device["key"])
        except HTTPError as exc:
            if exc.code in (401, 403):
                archive.save(slot, None)
                print("服务中心登记已撤销。下次启动可重新登记。本机配对未变。", flush=True)
                return False
            raise
        return True

    def watch():
        while True:
            try:
                if not pulse():
                    return
            except (OSError, ValueError):
                print("在线状态暂时无法更新，将重试。", flush=True)

            time.sleep(30)

    threading.Thread(target=watch, daemon=True).start()


def conversations(agents, archive=None):
    slots = list(agents)
    if {"codex", "qwen"}.issubset(agents):
        slots.append("shared")
    return {slot: Transcript(slot, archive) for slot in slots}


class Transcript:
    """Bounded completed turns shared by all authorized personal devices."""

    def __init__(self, slot="", archive=None):
        self.archive, self.slot = archive, slot
        self.lock = threading.Lock()
        self.restore()

    def restore(self):
        saved = self.archive.read(self.slot) if self.archive else None
        if saved:
            self.version, self.turns = saved["version"], saved["turns"]
            self.receiver, self.trimmed = saved["receiver"], saved["trimmed"]
            return
        self.version = 0
        self.turns = []
        self.receiver = ""
        self.trimmed = False

    def snapshot(self, known=None):
        result = {"version": self.version}
        if known != self.version:
            result.update(
                persistent=self.archive is not None,
                turns=self.turns.copy(),
                receiver=self.receiver,
                trimmed=self.trimmed,
            )
        return result

    def commit(self):
        self.version += 1
        if self.archive:
            try:
                self.archive.save(self.slot, self.snapshot())
            except sqlite3.Error:
                self.restore()
                raise

    def append(self, question, answer, author, shared):
        self.receiver = author if shared else ""
        if len(question) + len(answer) > 250000:
            answer = answer[:240000] + "（超长回复已截断）"
            self.trimmed = True
        self.turns.append([question, answer, author])
        while len(self.turns) > 50 or sum(len(q) + len(a) for q, a, _ in self.turns) > 250000:
            self.turns.pop(0)
            self.trimmed = True
        self.commit()

    def clear(self):
        self.turns.clear()
        self.receiver = ""
        self.trimmed = False
        self.commit()


class Handler(BaseHTTPRequestHandler):
    timeout = 12

    def log_message(self, *args):
        pass

    def reply(self, code, body, mime="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8", "backslashreplace")
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if hasattr(self.server, "ticket") or self.path not in ASSETS:
            return self.reply(404, {})
        name, mime = ASSETS[self.path]
        if Path(__file__).is_file() or getattr(sys, "frozen", False):
            body = (WEB / name).read_bytes()
        else:
            from zipfile import ZipFile

            with ZipFile(sys.argv[0]) as package:
                body = package.read("web/" + name)
        self.reply(200, body, mime)

    def do_POST(self):
        try:
            self.handle_post()
        except sqlite3.Error:
            self.reply(503, {"error": "工作站保存失败，请检查磁盘并核对结果，勿自动重发"})

    def handle_post(self):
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
        if self.path == "/desk":
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 48000:
                    raise ValueError
                data = json.loads(self.rfile.read(size))
                return self.reply(200, s.desk.request(s, data))
            except Invalid as exc:
                return self.reply(409, {"error": str(exc)})
            except (ValueError, RecursionError):
                return self.reply(400, {"error": "工作台请求无效"})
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
                if isinstance(version, str) and re.fullmatch("[0-9]{1,16}", version):
                    version = int(version)
                if self.path == "/history":
                    if not log.lock.acquire(False):
                        return self.reply(200, {"busy": True})
                    try:
                        snapshot = log.snapshot(version)
                        if data.get("deskPulse") == "1":
                            snapshot["deskPulse"] = s.desk.pulse(s.desk.state)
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


def create(port, agents, bind="127.0.0.1", archive=None, handler=Handler):
    logs = conversations(agents, archive)
    server = ThreadingHTTPServer((bind, port), handler)
    server.agents = agents
    server.auth = ("Bearer " + secrets.token_urlsafe(24)).encode()
    server.locks = {name: threading.Lock() for name in agents}
    server.transcripts = logs
    server.desk = Desk(archive)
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
    parser.add_argument(
        "--history", metavar="PROFILE", help="Save recent text locally under a private profile"
    )
    parser.add_argument("--hub-origin", help="Register this paired station in your hub account")
    parser.add_argument(
        "--codex-profile",
        action="append",
        default=[],
        metavar="NAME=DIR",
        help="Offer a trusted Codex home to all paired research desk clients",
    )
    parser.add_argument(
        "--community-origin", help="Enable Research Island at this service hub origin"
    )
    parser.add_argument(
        "--community-user", help="Enable public posting as this member for all paired devices"
    )
    args = parser.parse_args()
    if args.community_user and not args.community_origin:
        parser.error("--community-user requires --community-origin")
    if args.community_origin and not args.pair:
        parser.error("--community-origin requires --pair")
    if args.codex_profile and not args.codex:
        parser.error("--codex-profile requires --codex")
    if args.hub_origin and not (args.history and args.pair):
        parser.error("--hub-origin requires --pair and --history")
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
        profiles = {}
        for spec in args.codex_profile:
            label, sep, path = spec.partition("=")
            if (
                not sep
                or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", label)
                or label in profiles
                or not Path(path).is_absolute()
                or not Path(path).is_dir()
                or len(profiles) >= 12
            ):
                parser.error("Use a unique profile name and an absolute directory (max 12)")
            profiles[label] = str(Path(path).resolve())
        agents["codex"].profiles = profiles
    if args.workbench_qwen:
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
    archive = None
    if args.history is not None:
        import atexit

        try:
            archive = Archive(args.history, args.workspace)
        except (OSError, sqlite3.Error, ValueError):
            parser.error("无法打开个人记录。请检查名称、目录权限或该记录是否已在使用。")
        atexit.register(archive.close)
        print("已启用本机文字存储。所有配对设备均可查看，重启后请重新连接。", flush=True)
    if args.pair:
        from pairing import serve

        if args.hub_origin:
            import getpass

            if Path(__file__).is_file():
                sys.path.insert(
                    0, str(Path(__file__).resolve().parents[2] / "workspace" / "scripts")
                )
            from station_link import call

            try:
                announce(args.hub_origin, archive, call, getpass.getpass)
            except (OSError, ValueError, KeyError, sqlite3.Error):
                parser.error("登记失败。请检查服务中心地址及两分钟登记码。")

        island = None
        if args.community_origin:
            import atexit
            import getpass

            if Path(__file__).is_file():
                sys.path.insert(
                    0, str(Path(__file__).resolve().parents[2] / "workspace" / "scripts")
                )
            from station_link import call

            try:
                password = (
                    getpass.getpass("启用配对设备公开发帖，输入研究岛密码 ")
                    if args.community_user
                    else ""
                )
                island = Island(call, args.community_origin, args.community_user or "", password)
                del password
                atexit.register(island.logout)
            except (KeyError, ValueError, OSError):
                parser.error("请检查研究岛地址与登录信息")
        serve(agents, args.port, Handler, transcripts=conversations(agents, archive), island=island)
        raise SystemExit
    with create(args.port, agents, args.bind, archive) as server:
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
