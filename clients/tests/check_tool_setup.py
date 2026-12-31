"""Use the Linux GUI and browser with real Qwen Code and a loopback model only."""

import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from unittest.mock import patch

from station_manager import Manager, GLib
from gi.repository import Gdk
from station_access import ScopeError
from station_tools import Tools, validate, SetupError
import workbench_server as web
from check_qwen_web import Model, ThreadingHTTPServer, sync_playwright


class Service(Model):
    def do_GET(self):
        if self.path != "/v1/models":
            self.send_error(404)
            return
        if self.headers.get("Authorization") != "Bearer fixture-only":
            self.send_error(401)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"data": [{"id": "test"}, {"id": "<invalid>"}]}).encode())

    def do_POST(self):
        assert self.headers.get("Authorization") == "Bearer fixture-only"
        super().do_POST()


def pump(panel):
    deadline = time.monotonic() + 60
    while panel.busy or GLib.MainContext.default().pending():
        GLib.MainContext.default().iteration(False)
        assert time.monotonic() < deadline
        time.sleep(0.002)


def check(home, model, server, runtime):
    desk = server.app
    t = Tools(home)
    t.root.mkdir(mode=0o700)
    t.runtime.symlink_to(runtime)
    token = desk.pair(desk.access.issue())

    def tools():
        return desk.dispatch(token, dict(op="tools"))

    assert len(tools()["tools"]) == 1
    try:
        desk.dispatch(token, dict(op="configure"))
    except ScopeError:
        pass
    else:
        raise AssertionError("browser unexpectedly granted configuration access")
    win = Manager(desk.access)
    win.confirm = lambda *_: True
    win.stack.set_visible_child_name("tools")
    panel = win.tools
    pump(panel)
    assert panel.url.get_text().startswith("https://") and not panel.key.get_visibility()
    if os.getenv("SCITASTE_TEST_IMAGES"):
        time.sleep(0.2)
        pump(panel)
        w = win.get_window()
        Gdk.pixbuf_get_from_window(w, 0, 0, w.get_width(), w.get_height()).savev(
            str(Path(os.environ["SCITASTE_TEST_IMAGES"]) / "tools.png"), "png", [], []
        )
    url = f"http://127.0.0.1:{model.server_port}/v1"
    panel.key.set_text("never-send")
    panel.url.set_text(url)
    assert not panel.key.get_text()
    panel.key.set_text("bad")
    panel.fetch.clicked()
    pump(panel)
    assert "拒绝" in panel.feedback.get_text()
    panel.key.set_text("fixture-only")
    panel.fetch.clicked()
    pump(panel)
    assert panel.name.get_text() == "test", panel.feedback.get_text()
    panel.test.clicked()
    pump(panel)
    assert "成功" in panel.feedback.get_text(), panel.feedback.get_text()
    assert not t.file.exists()
    panel.default.set_active(True)
    panel.save.clicked()
    pump(panel)
    assert not panel.key.get_text() and t.file.stat().st_mode & 0o777 == 0o600
    assert tools()["defaultTool"] == "qwen" and len(tools()["tools"]) == 2
    original = t.read()["id"]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(f"http://127.0.0.1:{server.server_port}")
        page.fill("#code", desk.access.issue())
        page.click("#pair button")
        page.wait_for_selector("#tool:enabled")
        assert page.input_value("#tool") == "qwen"
        page.fill("#text", "测试")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert page.inner_text("article.assistant") == "千问测试"
        assert "fixture-only" not in page.evaluate("JSON.stringify(sessionStorage)")
        panel.disable.clicked()
        page.click("#refresh")
        page.locator("#tool option[value=qwen]").wait_for(state="detached")
        page.wait_for_selector("#tool:enabled")
        assert page.input_value("#tool") == "codex"
        panel.save.clicked()
        pump(panel)
        page.click("#refresh")
        page.locator("#tool option[value=qwen]").wait_for(state="attached")
        browser.close()
    panel.disable.clicked()
    assert len(tools()["tools"]) == 1
    panel.save.clicked()
    pump(panel)
    assert t.read()["id"] == original
    panel.key.set_text("new-key")
    panel.save.clicked()
    pump(panel)
    assert t.read()["id"] != original
    assert not desk.dispatch(token, dict(op="list", tool="qwen"))["threads"]
    panel.remove.clicked()
    assert len(tools()["tools"]) == 1 and not t.file.exists()
    win.destroy()
    print(
        "PASS model discovery, ACP probe, save, live activation, browser chat, disable, account isolation, removal"
    )


if __name__ == "__main__":
    for url in [
        "http://example.org",
        "https://a:b@test",
        "https://test?k=x",
        "http://localhost.invalid",
    ]:
        try:
            validate(url, "test", "test")
        except SetupError:
            continue
        raise AssertionError(url)
    with tempfile.TemporaryDirectory() as tmp, patch.object(web, "HOME", Path(tmp)), patch.object(
        web.chat.accounts, "SHARED", Path(tmp) / "shared"
    ), patch.object(web.chat.accounts, "ROOT", Path(tmp) / "accounts"), patch.dict(
        os.environ, SCITASTE_QWEN_HOME=""
    ), ThreadingHTTPServer(("127.0.0.1", 0), Service) as model, web.server(0) as server:
        for http in (model, server):
            threading.Thread(target=http.serve_forever, daemon=True).start()
        try:
            check(Path(tmp), model, server, Path(sys.argv[1]).resolve())
        finally:
            server.shutdown()
            model.shutdown()
