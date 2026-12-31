"""Isolated Chrome + real App Server with a loopback model. No user threads."""

import json
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from contextlib import contextmanager
import workbench_server as w
import linux_accounts as a


class Model(BaseHTTPRequestHandler):
    calls = 0
    blocked = threading.Event()
    release = threading.Event()

    def do_POST(self):
        Model.last_request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Model.calls += 1
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        if Model.calls == Model.block_on:
            Model.blocked.set()
            Model.release.wait(30)
            return
        for event in [
            dict(type="response.created", response=dict(id="resp_1")),
            dict(
                type="response.output_item.done",
                item=dict(
                    type="message",
                    id="msg_1",
                    role="assistant",
                    content=[dict(type="output_text", text="模拟回复 <img src=x>")],
                    status="completed",
                ),
            ),
            dict(
                type="response.completed", response=dict(id="resp_1", status="completed", output=[])
            ),
        ]:
            self.wfile.write(("data: " + json.dumps(event) + "\n\n").encode())


@contextmanager
def station(block_on=4):
    Model.block_on = block_on
    Model.calls = 0
    Model.blocked.clear()
    Model.release.clear()
    with patch.object(a, "ROOT"), patch.object(a, "SHARED"), patch.object(w, "HOME"):
        with tempfile.TemporaryDirectory(dir=".local") as tmp, ThreadingHTTPServer(
            ("127.0.0.1", 0), Model
        ) as mock, patch.object(a, "status", return_value="已登录"), patch.object(a, "proxied"):
            threading.Thread(target=mock.serve_forever, daemon=True).start()
            root = Path(tmp).resolve()
            a.ROOT = root / "accounts"
            a.ROOT.mkdir(mode=0o700)
            a.SHARED = root / "shared"
            a.SHARED.mkdir()
            w.HOME = root / "web"
            home, _ = a.profile("fixture", True)
            (home / "config.toml").write_text(f"""
cli_auth_credentials_store = "file"
model_provider = "localtest"
model = "test"
[model_providers.localtest]
name = "localtest"
base_url = "http://127.0.0.1:{mock.server_port}/v1"
wire_api = "responses"
""")
            w.chat.select("fixture")
            with w.chat.Session("fixture", lambda *_: None) as client:
                client.chat("", tmp if Path(tmp).is_absolute() else str(root), "", "原始会话")
                tid = client.tid
            srv = w.server(0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                yield w, srv, tid, Model
            finally:
                Model.release.set()
                for server in (srv, mock):
                    server.shutdown()
                    server.server_close()
