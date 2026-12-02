"""Authenticated HTTPS gateway to an existing loopback-only SciTaste service."""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import http.client
import ipaddress
import json
import ssl
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "private/remote-access/gateway.json"
MAX_BODY = 4 * 1024 * 1024
FORWARDED_HEADERS = {
    "accept",
    "accept-encoding",
    "accept-language",
    "content-type",
    "if-none-match",
    "if-modified-since",
    "range",
    "user-agent",
    "cookie",
    "x-fastresearch-csrf",
}
HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
    "server",
    "date",
    "cache-control",
}


def read_config(path):
    path = Path(path)
    if path.is_symlink() or path.stat().st_size > 16384 or path.stat().st_mode & 0o077:
        raise ValueError("Gateway configuration must be a bounded private file")
    value = json.loads(path.read_text())
    address = ipaddress.ip_address(value["bind_host"])
    if not address.is_private or address.is_unspecified or address.is_multicast:
        raise ValueError("This gateway requires an explicit private network address")
    for key in ("bind_port", "upstream_port"):
        if type(value[key]) is not int or not 1024 <= value[key] <= 65535:
            raise ValueError("Invalid unprivileged port")
    if value.get("schema_version") != 1 or value.get("upstream_host") != "127.0.0.1":
        raise ValueError("Only the owned loopback upstream is supported")
    if len(bytes.fromhex(value["credential_sha256"])) != 32:
        raise ValueError("A generated high-entropy credential digest is required")
    for key in ("certificate", "private_key"):
        if not Path(value[key]).is_file():
            raise ValueError("TLS material is unavailable")
    return value


class GatewayServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64

    def __init__(self, config):
        self.config = config
        self.attempts = {}
        self.attempt_lock = threading.Lock()
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(config["certificate"], config["private_key"])
        self.context = context
        super().__init__((config["bind_host"], config["bind_port"]), GatewayHandler)

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(20)
        return self.context.wrap_socket(
            connection, server_side=True, do_handshake_on_connect=False
        ), address


class GatewayHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_request(self, code="-", size="-"):
        # Neither credentials, query strings nor project locators enter the log.
        self.log_message("%s %s", self.command, code)

    def reply(self, code, message, challenge=False):
        body = message.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Connection", "close")
        if challenge:
            self.send_header(
                "WWW-Authenticate",
                'Basic realm="SciTaste private workspace", charset="UTF-8"',
            )
        self.end_headers()
        self.close_connection = True
        if self.command != "HEAD":
            self.wfile.write(body)

    def authenticated(self):
        header = self.headers.get_all("Authorization", [])
        if not header:
            self.reply(401, "请使用此安装的访问账号登录 SciTaste。", challenge=True)
            return False
        peer = self.client_address[0]
        now = time.monotonic()
        with self.server.attempt_lock:
            self.server.attempts = {
                ip: record
                for ip, record in self.server.attempts.items()
                if now - record[0] < 60
            }
            record = self.server.attempts.get(peer, (now, 0))
            if record[1] >= 8:
                self.reply(429, "登录尝试过多，请一分钟后重试。")
                return False
        valid = False
        try:
            if len(header) == 1 and len(header[0]) <= 2048:
                scheme, encoded = header[0].split(" ", 1)
                if scheme.lower() == "basic":
                    credentials = base64.b64decode(encoded, validate=True)
                    valid = hmac.compare_digest(
                        hashlib.sha256(credentials).hexdigest(),
                        self.server.config["credential_sha256"],
                    )
        except (ValueError, UnicodeError):
            pass
        if not valid:
            with self.server.attempt_lock:
                self.server.attempts[peer] = (record[0], record[1] + 1)
            self.reply(401, "账号或密码不正确。", challenge=True)
        return valid

    def proxy(self):
        config = self.server.config
        authority = f"{config['bind_host']}:{config['bind_port']}"
        origin = "https://" + authority
        target = urlsplit(self.path)
        if (
            len(self.headers.get_all("Host", [])) != 1
            or self.headers.get("Host") != authority
        ):
            self.reply(403, "访问地址未登记。")
            return
        if (
            target.scheme
            or target.netloc
            or not self.path.startswith("/")
            or self.path.startswith("//")
        ):
            self.reply(400, "请求地址无效。")
            return
        if not self.authenticated():
            return
        request_origin = self.headers.get("Origin")
        if (request_origin is not None and request_origin != origin) or (
            self.headers.get("Sec-Fetch-Site") == "cross-site"
            and self.headers.get("Sec-Fetch-Mode") != "navigate"
        ):
            self.reply(403, "仅接受已登录页面的同源请求。")
            return
        if self.command not in {"GET", "HEAD"} and request_origin != origin:
            self.reply(403, "写入请求必须来自当前已登录页面。")
            return
        if (
            self.headers.get("Transfer-Encoding")
            or len(self.headers.get_all("Content-Length", [])) > 1
        ):
            self.reply(400, "不支持此请求体格式。")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.reply(400, "请求长度无效。")
            return
        if not 0 <= length <= MAX_BODY:
            self.reply(413, "请求体过大。")
            return
        body = self.rfile.read(length) if length else None
        if length and len(body) != length:
            self.reply(400, "请求体不完整。")
            return
        headers = {
            key: value
            for key, value in self.headers.items()
            if key.lower() in FORWARDED_HEADERS
        }
        upstream_authority = f"127.0.0.1:{config['upstream_port']}"
        headers["Host"] = upstream_authority
        if request_origin:
            headers["Origin"] = "http://" + upstream_authority
        headers["Sec-Fetch-Site"] = "same-origin"
        upstream = http.client.HTTPConnection(
            "127.0.0.1", config["upstream_port"], timeout=180
        )
        started = False
        try:
            upstream.request(self.command, self.path, body=body, headers=headers)
            response = upstream.getresponse()
            self.send_response(response.status)
            for key, value in response.getheaders():
                if key.lower() in HOP_HEADERS:
                    continue
                if key.lower() == "location":
                    value = value.replace(
                        "http://" + upstream_authority + "/", origin + "/"
                    )
                self.send_header(key, value)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            started = True
            self.close_connection = True
            if self.command != "HEAD":
                while block := response.read(64 * 1024):
                    self.wfile.write(block)
        except (OSError, http.client.HTTPException):
            if not started:
                self.reply(502, "本机 SciTaste 服务暂不可用。")
        finally:
            upstream.close()

    do_GET = proxy
    do_HEAD = proxy
    do_POST = proxy
    do_PUT = proxy
    do_PATCH = proxy
    do_DELETE = proxy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG)
    args = parser.parse_args()
    config = read_config(args.config)
    server = GatewayServer(config)
    print("SciTaste authenticated private-network gateway started.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
