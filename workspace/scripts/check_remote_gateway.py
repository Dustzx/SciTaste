"""Authenticated HTTPS deployment checks with a synthetic loopback upstream."""

import base64
import http.client
import json
import socket
import ssl
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from manage_remote_access import prepare
from remote_gateway import GatewayServer, read_config


def main():
    seen, checks = [], []

    class Upstream(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(dict(self.headers))
            body = json.dumps(
                {"private": "synthetic", "csrf_token": "fixture-token"}
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        do_HEAD = do_GET

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.headers.get("X-FastResearch-CSRF") != "fixture-token":
                self.send_response(403)
                self.send_header("Content-Length", "0")
                self.end_headers()
            else:
                self.do_GET()

        def log_message(self, *_):
            pass

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
    threading.Thread(target=upstream.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(prefix="scitaste-gateway-") as temporary:
        directory = Path(temporary) / "access"
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        path = prepare("127.0.0.1", port, directory, upstream.server_port)
        original = (directory / "ACCESS.txt").read_bytes()
        assert prepare("127.0.0.1", port, directory, upstream.server_port) == path
        assert (directory / "ACCESS.txt").read_bytes() == original
        assert path.stat().st_mode & 0o777 == 0o600
        checks.append(
            "installation keeps credentials and TLS material private and is idempotent"
        )
        password = next(
            line.split("：", 1)[1]
            for line in original.decode().splitlines()
            if line.startswith("密码：")
        )
        authorization = (
            "Basic " + base64.b64encode(("scitaste:" + password).encode()).decode()
        )
        config = read_config(path)
        server = GatewayServer(config)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        context = ssl.create_default_context(cafile=str(directory / "server.crt"))

        def request(route="/", method="GET", authenticated=True, **extra):
            headers = {"Authorization": authorization} if authenticated else {}
            headers.update(extra)
            connection = http.client.HTTPSConnection(
                "127.0.0.1", port, context=context, timeout=5
            )
            try:
                connection.request(
                    method,
                    route,
                    body=b"{}" if method == "POST" else None,
                    headers=headers,
                )
                response = connection.getresponse()
                return response.status, dict(response.getheaders()), response.read()
            finally:
                connection.close()

        for route in ["/", "/api/private", "/assets/test.js", "/studio/"]:
            status, headers, body = request(route, authenticated=False)
            assert (
                status == 401
                and "WWW-Authenticate" in headers
                and b"synthetic" not in body
            )
        assert not seen
        checks.append(
            "every unauthenticated page, asset and private API is rejected before reaching upstream"
        )
        assert request(Authorization="Basic invalid")[0] == 401
        status, headers, body = request()
        assert status == 200 and json.loads(body)["private"] == "synthetic"
        assert headers["Cache-Control"] == "no-store"
        assert (
            seen[-1]["Host"] == f"127.0.0.1:{upstream.server_port}"
            and "Authorization" not in seen[-1]
        )
        checks.append(
            "trusted TLS and valid credentials reach the owned loopback service without forwarding credentials"
        )
        assert request(method="HEAD")[2] == b""
        checks.append("HEAD preserves response metadata without returning a body")
        count = len(seen)
        assert request(Host="unregistered.example")[0] == 403
        assert request(Origin="https://unregistered.example")[0] == 403
        assert (
            request(**{"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "cors"})[0]
            == 403
        )
        assert len(seen) == count
        checks.append(
            "wrong hosts and cross-origin requests cannot borrow the gateway identity"
        )
        assert request(method="POST")[0] == 403
        origin = f"https://127.0.0.1:{port}"
        assert request(method="POST", Origin=origin)[0] == 403
        assert (
            request(
                method="POST", Origin=origin, **{"X-FastResearch-CSRF": "fixture-token"}
            )[0]
            == 200
        )
        assert seen[-1]["Origin"] == f"http://127.0.0.1:{upstream.server_port}"
        checks.append(
            "same-origin POST preserves the backend CSRF gate instead of bypassing it"
        )
        assert (
            request(method="POST", Origin=origin, **{"Content-Length": "4194305"})[0]
            == 413
        )
        checks.append("oversized request bodies are rejected before proxying")
        for _ in range(8):
            request(Authorization="Basic invalid")
        assert request()[0] == 429
        checks.append("repeated failed logins are rate limited")
        server.shutdown()
        server.server_close()
    upstream.shutdown()
    upstream.server_close()
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "external_calls": 0,
                "research_changes": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
