"""Ephemeral Android pairing. Only the desktop viewer can mint QR codes."""

import asyncio
import hashlib
import io
import ipaddress
import json
import secrets
import socket
import ssl
import subprocess
import tempfile
import threading
import time
import webbrowser
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import segno


def discover():
    routes = []
    try:
        interfaces = json.loads(subprocess.check_output(["ip", "-j", "addr", "show", "up"]))
        for nic in interfaces:
            if nic["ifname"].startswith(("docker", "veth", "br-", "virbr")):
                continue
            routes.extend(
                item["local"]
                for item in nic["addr_info"]
                if item["scope"] == "global" and not item.get("deprecated")
            )
    except (OSError, subprocess.CalledProcessError):
        routes = [x[4][0] for x in socket.getaddrinfo(socket.gethostname(), None)]
    addresses = []
    for raw in routes:
        ip = ipaddress.ip_address(raw)
        if (
            ip.is_loopback
            or ip.is_link_local
            or ip.is_unspecified
            or ip.is_multicast
            or ip.is_reserved
        ):
            continue
        if ip.version == 4 and not ip.is_private:
            continue
        if str(ip) not in addresses:
            addresses.append(str(ip))
    return sorted(addresses, key=lambda a: (":" in a, not ipaddress.ip_address(a).is_global))[:6]


class Ticket:
    def __init__(self, prefix):
        self.prefix = prefix
        self.guard = threading.Lock()
        self.used = False
        self.expiry = 0

    def issue(self):
        with self.guard:
            if self.used:
                return None
            if time.monotonic() >= self.expiry:
                self.nonce = secrets.token_urlsafe(24)
                self.expiry = time.monotonic() + 180
            return self.prefix + self.nonce

    def renew(self):
        with self.guard:
            if self.used:
                self.used = False
                self.expiry = 0

    def consume(self, auth):
        with self.guard:
            if self.used or time.monotonic() >= self.expiry:
                return False
            if not secrets.compare_digest(auth, ("Bearer " + self.nonce).encode()):
                return False
            self.used = True
            return True


def identity(addresses):
    with tempfile.TemporaryDirectory() as directory:
        key, pem = (Path(directory) / name for name in ("key.pem", "cert.pem"))
        names = ",".join("IP:" + str(ipaddress.ip_address(a)) for a in addresses)
        subprocess.run(
            [
                "openssl",
                "req",
                "-new",
                "-x509",
                "-nodes",
                "-newkey",
                "rsa:2048",
                "-keyout",
                str(key),
                "-out",
                str(pem),
                "-days",
                "30",
                "-subj",
                "/CN=SciTaste",
                "-addext",
                "subjectAltName=" + names,
            ],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(pem, key)
        pin = hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem.read_text())).hexdigest()
        return ctx, pin


class Desktop(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if (
            self.headers.get("Host") != self.server.host
            or self.path != self.server.path
            or self.headers.get("Origin") != "http://" + self.server.host
        ):
            self.send_error(403)
            return
        self.server.ticket.renew()
        self.send_response(303)
        self.send_header("Location", self.server.path)
        self.end_headers()

    def do_GET(self):
        if self.headers.get("Host") != self.server.host or self.path != self.server.path:
            self.send_error(404)
            return
        code = self.server.ticket.issue()
        if code:
            buf = io.BytesIO()
            segno.make_qr(code, error="m").save(buf, kind="png", scale=7, border=4)
            import base64

            content = (
                '<img alt="配对二维码" src="data:image/png;base64,'
                + base64.b64encode(buf.getvalue()).decode()
                + '">'
            )
            content += "<p>打开 SciTaste Open，轻点「扫码连接电脑」。</p><small>仅限本人扫码 · 三分钟内有效 · 过期后刷新此页</small>"
        else:
            content = "<h2>配对码已使用</h2><p>新设备能查看当前工作站的近期文字并使用已启用的助手。仅限本人。</p><form method=post><button>为另一台设备生成一次性二维码</button></form>"
        body = (
            '<!doctype html><meta charset="utf-8"><title>SciTaste Open</title>'
            "<style>body{margin:6vh auto;text-align:center;color:#342348;background:#f6f4fc;font:18px system-ui}"
            "img{width:min(78vw,54vh,480px);image-rendering:pixelated;border-radius:20px}small{color:#695682}</style>"
            "<h1>SciTaste Open</h1>"
            + content
            + f'<p><a href="http://127.0.0.1:{self.server.browser_port}/" target="_blank" rel="noreferrer">打开电脑对话与科研台</a> · 输入终端连接码</p>'
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html;charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; img-src data:; style-src 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'",
        )
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class IPv6Server(ThreadingHTTPServer):
    address_family = socket.AF_INET6


def start(stack, server):
    stack.enter_context(server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    stack.callback(server.shutdown)


def serve(
    agents,
    port,
    handler,
    addresses=None,
    advertise=None,
    launch=True,
    transcripts=None,
    island=None,
):
    if transcripts is None:
        from server import conversations

        transcripts = conversations(agents)
    addresses = discover() if addresses is None else addresses
    with ExitStack() as stack:
        sockets = []
        for addr in addresses:
            try:
                server = (IPv6Server if ":" in addr else ThreadingHTTPServer)((addr, port), handler)
            except OSError:
                continue
            port = server.server_port
            stack.callback(server.server_close)
            sockets.append(server)
        if not sockets:
            raise SystemExit("无法启动连接服务。请确认电脑已联网，且服务端口未被占用。")
        routes = advertise or [s.server_address[0] for s in sockets]
        ctx, pin = identity(routes)
        token = ("Bearer " + secrets.token_urlsafe(24)).encode()
        ticket = Ticket(f"ST2|{','.join(routes)}|{port}|{pin}|")
        locks = {name: threading.Lock() for name in agents}
        loop = asyncio.new_event_loop()
        thread = threading.Thread(target=loop.run_forever, daemon=True)
        thread.start()

        def stop():
            for agent in agents.values():
                asyncio.run_coroutine_threadsafe(agent.close(), loop).result()
            loop.call_soon_threadsafe(loop.stop)
            thread.join()
            loop.close()

        stack.callback(stop)
        browser = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        browser.auth, browser.agents, browser.locks, browser.loop = token, agents, locks, loop
        from desk import Desk

        browser.transcripts = transcripts
        browser.desk = Desk(next(iter(transcripts.values())).archive, island)
        start(stack, browser)
        for s in sockets:
            s.transcripts = transcripts
            s.desk = browser.desk
            s.auth, s.ticket, s.agents, s.locks, s.loop = token, ticket, agents, locks, loop
            s.socket = ctx.wrap_socket(s.socket, server_side=True, do_handshake_on_connect=False)
            start(stack, s)
        viewer = ThreadingHTTPServer(("127.0.0.1", 0), Desktop)
        viewer.ticket = ticket
        viewer.browser_port = browser.server_port
        viewer.host = "127.0.0.1:" + str(viewer.server_port)
        viewer.path = "/" + secrets.token_urlsafe(24)
        start(stack, viewer)
        url = "http://" + viewer.host + viewer.path
        print("在这台电脑打开配对页", url, flush=True)
        print(
            "本机对话",
            "http://127.0.0.1:" + str(browser.server_port),
            "连接码",
            token[7:].decode(),
            flush=True,
        )
        if launch:
            webbrowser.open(url)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
