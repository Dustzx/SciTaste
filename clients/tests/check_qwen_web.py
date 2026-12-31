"""Run with a local npm prefix argument. Real Qwen and Codex, fake loopback models."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import threading
import time
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from station_fixture import station


class Model(BaseHTTPRequestHandler):
    resumed = False
    blocked = threading.Event()
    release = threading.Event()

    def do_GET(self):
        self.send_error(404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = json.dumps(body["messages"], ensure_ascii=False)
        assert "Codex 草稿" not in messages
        if "第二轮" in messages and "第一轮" in messages and "千问测试" in messages:
            Model.resumed = True
        if "请等待" in messages:
            Model.blocked.set()
            Model.release.wait(45)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for text in ("千问", "测试", ""):
            delta = dict(role="assistant", content=text)
            choice = dict(index=0, delta=delta, finish_reason=None if text else "stop")
            event = dict(
                id="test",
                model="test",
                object="chat.completion.chunk",
                created=int(time.time()),
                choices=[choice],
            )
            self.wfile.write(("data: " + json.dumps(event) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def check(root, port):
    profile = root / "profile"
    profile.mkdir(mode=0o700)
    settings = profile / ".qwen"
    settings.mkdir()
    (settings / ".env").write_text(
        f"OPENAI_API_KEY=local-test\nOPENAI_BASE_URL=http://127.0.0.1:{port}/v1\nOPENAI_MODEL=test\n"
    )
    (settings / "settings.json").write_text(
        json.dumps(
            {
                "security": {"auth": {"selectedType": "openai"}},
                "model": {"name": "test"},
                "general": {"enableAutoUpdate": False},
            }
        )
    )
    with patch.dict(os.environ, SCITASTE_QWEN_HOME=str(root)), station() as (
        w,
        srv,
        tid,
        _,
    ), sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.set_default_timeout(60000)
        page.goto(f"http://127.0.0.1:{srv.server_port}")
        page.fill("#code", w.issue())
        page.click("#pair button")
        page.click("#list button")
        page.wait_for_selector("article.assistant")
        page.fill("#text", "Codex 草稿")

        def switch(name):
            page.select_option(
                "#tool", "solo-" + name if page.evaluate("sessionStorage.current") else name
            )
            page.wait_for_selector("#tool:enabled")
            assert page.evaluate("sessionStorage.tool") == name, page.inner_text("#status")

        switch("qwen")
        assert page.locator("#modelLoad").is_hidden() and page.locator("#attach").is_hidden()
        assert not page.input_value("#text") and not page.locator("#list button").count()
        for prompt in ("第一轮", "第二轮"):
            page.fill("#text", prompt)
            page.click("#send")
            page.locator("#status").filter(has_text="已完成").wait_for()
            assert page.locator("article.assistant").last.inner_text() == "千问测试"
            page.fill("#text", "Qwen 草稿")
            switch("codex")
            assert page.input_value("#text") == "Codex 草稿"
            assert page.evaluate("sessionStorage.current") == tid
            assert page.locator("#modelLoad").is_visible() and page.locator("#attach").is_visible()
            switch("qwen")
            assert page.input_value("#text") == "Qwen 草稿"
        assert Model.resumed
        page.reload()
        page.wait_for_selector("article.assistant")
        assert page.locator("article.assistant").count() == 2
        assert page.input_value("#tool") == "qwen"
        page.fill("#text", "请等待")
        page.click("#send")
        assert Model.blocked.wait(45)
        assert page.locator("#tool").is_disabled()
        page.reload()
        page.locator("#send").filter(has_text="停止").click()
        page.locator("#status").filter(has_text="已停止").wait_for()
        switch("codex")
        browser.close()
        print("PASS Qwen ACP, native resume, provider isolation, drafts, reload and stop")


if __name__ == "__main__":
    with TemporaryDirectory() as folder, ThreadingHTTPServer(("127.0.0.1", 0), Model) as http:
        root = Path(folder)
        (root / "node_modules").symlink_to(Path(sys.argv[1]).resolve() / "node_modules")
        threading.Thread(target=http.serve_forever, daemon=True).start()
        try:
            check(root, http.server_port)
        finally:
            Model.release.set()
            http.shutdown()
