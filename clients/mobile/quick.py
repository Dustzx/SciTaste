"""Self-contained desktop entry. Pairing and community access are opt-in."""

import asyncio
import base64
from contextlib import ExitStack
import datetime
from http.server import ThreadingHTTPServer
import io
import ipaddress
import json
import os
from pathlib import Path
import secrets
import ssl
import sys
import tempfile
import threading
import webbrowser

import segno
import psutil
import socket
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from desk import Island
from easy_providers import Agent, DashAgent, ProtocolError, codex, dash
from pairing import start, Ticket
from server import Handler, Transcript, create

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "workspace/scripts"))
from station_link import call


def certificate(addresses):
    private = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "SciTaste")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(private.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=30))
        .add_extension(
            x509.SubjectAlternativeName(
                [x509.IPAddress(ipaddress.ip_address(a)) for a in addresses]
            ),
            critical=False,
        )
        .sign(private, hashes.SHA256())
    )
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "session.pem"
        path.write_bytes(
            cert.public_bytes(serialization.Encoding.PEM)
            + private.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
        ctx.load_cert_chain(path)
    return ctx, cert.fingerprint(hashes.SHA256()).hex()


def discover():
    routes = []
    for device, items in psutil.net_if_addrs().items():
        if device.startswith(("docker", "veth", "br-", "virbr")):
            continue
        for row in items:
            if row.family == socket.AF_INET:
                ip = ipaddress.ip_address(row.address)
                if ip.is_private and not (
                    ip.is_loopback or ip.is_link_local or ip.is_unspecified or ip.is_reserved
                ):
                    routes.append(row.address)
    return list(dict.fromkeys(routes))[:6]


def pair(local, stack):
    sockets = []
    port = 0
    for addr in discover():
        if ":" in addr:
            continue
        try:
            remote = stack.enter_context(ThreadingHTTPServer((addr, port), Handler))
        except OSError:
            continue
        sockets.append(remote)
        port = remote.server_port
    if not sockets:
        raise ProtocolError("请将手机和电脑连到同一 Wi-Fi，再打开配对。电脑可独立使用。")
    routes = [s.server_address[0] for s in sockets]
    ctx, pin = certificate(routes)
    ticket = Ticket(f"ST2|{','.join(routes)}|{port}|{pin}|")
    for remote in sockets:
        for name in ("agents", "locks", "loop", "desk", "transcripts", "auth"):
            setattr(remote, name, getattr(local, name))
        remote.ticket = ticket
        remote.socket = ctx.wrap_socket(
            remote.socket, server_side=True, do_handshake_on_connect=False
        )
        threading.Thread(target=remote.serve_forever, daemon=True).start()
        stack.callback(remote.shutdown)
    return ticket


class Owner:
    def __init__(self, local, stack, folder, work):
        self.local = local
        local.desk.quick = True
        self.folder, self.work, self.stack = folder, work, stack
        self.login_url = ""
        self.once = secrets.token_urlsafe(32)
        self.key = secrets.token_urlsafe(32)
        self.guard = threading.Lock()
        self.stop = threading.Event()
        self.pending = ""
        self.error = ""
        self.ticket = None

    def prepare(self, provider, key):
        try:
            if provider == "codex":
                agent = codex(
                    self.folder,
                    self.work,
                    lambda msg: setattr(self, "pending", msg),
                    lambda url: setattr(self, "login_url", url),
                    self.stop,
                )
            elif provider == "dash":
                dash(key)
                agent = DashAgent(key, self.work)
            else:
                agent = Agent("demo", [], self.work)
            s = self.local
            with self.guard, s.desk.lock:
                s.locks[provider] = threading.Lock()
                s.transcripts[provider] = Transcript(provider)
                if not s.agents or list(s.agents) == ["demo"]:
                    s.desk.default = provider
                s.agents[provider] = agent
                s.desk.state = dict(s.desk.state, version=s.desk.state["version"] + 1)
        except ProtocolError as exc:
            self.error = str(exc)
        except Exception:
            self.error = "登录未完成，请检查网络和可用空间后重试。"
        finally:
            self.login_url = ""
            self.pending = ""

    def manage(self, auth, data):
        op = data.get("op")
        with self.guard:
            if op == "enter" and self.once and secrets.compare_digest(auth, self.once.encode()):
                self.once = None
                return {"owner": self.key}
            if not secrets.compare_digest(auth, self.key.encode()):
                raise PermissionError
            s = self.local
            if op == "connect":
                provider = data.get("provider")
                if (
                    provider not in ("codex", "dash", "demo")
                    or provider in s.agents
                    or self.pending
                ):
                    raise ProtocolError("请等待连接完成或选择其他平台")
                self.login_url = ""
                self.pending = "正在连接…"
                self.error = ""
                threading.Thread(
                    target=self.prepare, args=(provider, data.get("key", "")), daemon=True
                ).start()
            elif op == "phone" and s.agents:
                if not self.ticket:
                    self.ticket = pair(s, self.stack)
                self.ticket.renew()
                code = self.ticket.issue()
                if not code:
                    raise ProtocolError("请重新生成配对码")
                png = io.BytesIO()
                segno.make_qr(code, error="m").save(png, kind="png", scale=6, border=4)
                return dict(qr=base64.b64encode(png.getvalue()).decode())
            elif op == "island" and not s.desk.island:
                origin = data["origin"].rstrip("/")
                if not data["user"] or not data["password"]:
                    raise ProtocolError("请输入研究岛账号与密码")
                island = Island(call, origin, data["user"], data["password"])
                self.stack.callback(island.logout)
                s.desk.island = island
            elif op == "stop":
                self.stop.set()
                return {}
            elif op != "status":
                raise ProtocolError("暂不可用")
            return dict(
                active=list(s.agents),
                pending=self.pending,
                loginURL=self.login_url if self.pending else "",
                error=self.error,
                community=bool(s.desk.island),
                chat=s.auth[7:].decode() if s.agents else "",
            )


class DesktopHandler(Handler):
    def handle_post(self):
        if self.path != "/owner":
            return super().handle_post()
        host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get("Host") != host or self.headers.get("Origin") != "http://" + host:
            return self.reply(403, {})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 8192:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
                raise ValueError
            result = self.server.owner.manage(self.headers.get("X-Desktop", "").encode(), data)
            return self.reply(200, result)
        except PermissionError:
            return self.reply(403, dict(error="请从电脑重新打开 SciTaste"))
        except ProtocolError as exc:
            return self.reply(400, dict(error=str(exc)))
        except (ValueError, TypeError, KeyError, OSError, RecursionError):
            return self.reply(400, dict(error="请检查服务地址、网络与登录信息"))


def main():
    os.umask(0o077)
    folder = Path.home() / ".scitaste-open"
    folder.mkdir(mode=0o700, exist_ok=True)
    if folder.is_symlink() or (os.name != "nt" and folder.stat().st_mode & 0o077):
        raise SystemExit("请检查用户目录 .scitaste-open 的权限")
    with ExitStack() as stack:
        work = stack.enter_context(tempfile.TemporaryDirectory(prefix="scitaste-"))
        s = create(0, {}, handler=DesktopHandler)
        owner = s.owner = Owner(s, stack, folder, work)

        def close():
            for agent in s.agents.values():
                asyncio.run_coroutine_threadsafe(agent.close(), s.loop).result(timeout=8)
            s.loop.call_soon_threadsafe(s.loop.stop)
            s.worker.join()
            s.loop.close()

        stack.callback(close)
        start(stack, s)
        url = f"http://127.0.0.1:{s.server_port}/#open={owner.once}"
        if "--smoke" in sys.argv:
            from urllib.request import ProxyHandler, build_opener

            client = build_opener(ProxyHandler({}))
            assert b"quick" in client.open(url).read()
            certificate(["127.0.0.1"])
            return
        if "--no-browser" in sys.argv or not webbrowser.open(url):
            print(url, flush=True)
        try:
            owner.stop.wait()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
