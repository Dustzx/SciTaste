"""Cross-provider browser flow. Disposable accounts, real CLIs, loopback models."""

import json
import os
from pathlib import Path
import sys
import threading
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from check_qwen_web import Model
from station_fixture import station
from station_tools import Tools


class Recorder(Model):
    prompts = []

    def do_POST(self):
        # Qwen may also issue background calls. Retain just the model inputs.
        import io

        raw = self.rfile.read(int(self.headers["Content-Length"]))
        self.prompts.append(json.dumps(json.loads(raw)["messages"], ensure_ascii=False))
        self.rfile = io.BytesIO(raw)
        super().do_POST()


def test(runtime, mock):
    with patch.dict(os.environ, SCITASTE_QWEN_HOME=""), station(block_on=99) as (
        web,
        server,
        tid,
        codex,
    ), sync_playwright() as pw:
        t = Tools(web.HOME)
        t.root.mkdir(mode=0o700)
        t.runtime.symlink_to(runtime)
        t.configure(f"http://127.0.0.1:{mock.server_port}/v1", "fixture", "test")
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1180, "height": 850})
        page.on("pageerror", lambda error: print("JS", error))
        page.set_default_timeout(30000)
        page.goto(f"http://127.0.0.1:{server.server_port}")
        page.fill("#code", web.issue())
        page.click("#pair button")
        page.click("#list button")
        page.wait_for_selector("article.assistant")
        page.fill("#text", "Codex 草稿")
        page.select_option("#tool", "qwen")
        page.wait_for_selector(".author.codex")
        assert page.input_value("#tool") == "qwen" and page.input_value("#text") == "Codex 草稿"
        page.fill("#text", "交接给千问")
        page.click("#send")
        assert "原始会话" in page.inner_text("#shareHistory")
        assert "Codex 草稿" not in page.inner_text("#shareDialog")
        page.click("#shareCancel")
        assert not Recorder.prompts and page.input_value("#text") == "交接给千问"

        def send():
            page.click("#send")
            page.click("#shareOK")
            page.wait_for_selector("#tool:enabled")
            status = page.inner_text("#status")
            assert "已完成" in status, status

        send()
        assert any(
            "原始会话" in x and "模拟回复" in x and "交接给千问" in x for x in Recorder.prompts
        )
        assert page.locator(".author").all_text_contents() == ["Codex · 已带入", "Qwen Code"]
        shared_id = page.evaluate("sessionStorage.current")
        page.select_option("#mode", "review")
        page.click("#review")
        assert page.input_value("#tool") == "codex"
        send()
        body = json.dumps(codex.last_request["input"], ensure_ascii=False)
        assert "千问测试" in body and "复核" in body and "Codex 草稿" not in body
        assert page.evaluate("sessionStorage.current") == shared_id
        page.click("#merge")
        assert page.input_value("#tool") == "qwen"
        page.click("#send")
        page.select_option("#shareCount", "1")
        assert "原始会话" not in page.inner_text("#shareHistory")
        page.click("#shareOK")
        page.wait_for_selector("#tool:enabled")
        assert "已完成" in page.inner_text("#status"), page.inner_text("#status")
        assert any(
            "综合之前" in x and "复核" in x and "原始会话" not in x for x in Recorder.prompts
        )
        page.reload()
        page.wait_for_selector("#tool:enabled")
        assert page.input_value("#mode") == "review"
        assert page.locator(".author").all_text_contents() == [
            "Codex · 已带入",
            "Qwen Code",
            "Codex",
            "Qwen Code",
        ]
        assert page.evaluate("sessionStorage.current") == shared_id
        if os.getenv("SCITASTE_TEST_IMAGES"):
            path = Path(os.environ["SCITASTE_TEST_IMAGES"])
            page.screenshot(path=path / "shared.png")
            page.fill("#text", "请对比两份回答中最重要的分歧。")
            page.click("#send")
            page.select_option("#shareCount", "2")
            page.screenshot(path=path / "preview.png")
            page.click("#shareCancel")
        page.set_viewport_size({"width": 360, "height": 740})
        assert page.evaluate("document.querySelector('header').scrollWidth <= innerWidth")
        page.set_viewport_size({"width": 1180, "height": 850})
        page.select_option("#mode", "solo")
        page.wait_for_selector("#tool:enabled")
        assert not page.locator("#list button").count()
        page.select_option("#tool", "codex")
        page.wait_for_selector("#tool:enabled")
        assert (
            page.input_value("#text") == "Codex 草稿"
            and page.evaluate("sessionStorage.current") == tid
        )
        assert page.locator(".threadRow").count() == 1
        browser.close()
        print(
            "PASS independent → shared, cancel, Qwen, Codex review, limited context, synthesis, refresh and independent drafts"
        )


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Recorder) as mock:
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            test(Path(sys.argv[1]).resolve(), mock)
        finally:
            mock.shutdown()
