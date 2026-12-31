"""End-to-end checks for the service hub, with no real user sessions or data."""

import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

import service_hub as h
import station_link
from playwright.sync_api import sync_playwright


def connect(srv, page, device):
    sys.path.insert(0, str(h.ROOT / "clients"))
    import workbench_server as web

    pulse = dict(node=device["node"], protocol="2")

    def poll():
        return station_link.call(srv.origin, "heartbeat", pulse, device["key"])["request"]

    with (
        tempfile.TemporaryDirectory() as tmp,
        patch.object(web, "HOME", Path(tmp)),
        patch.object(web.Codex, "threads", return_value=[]),
        patch.object(web.Codex, "account", return_value="fixture"),
        web.server(0) as work,
    ):
        threading.Thread(target=work.serve_forever, daemon=True).start()
        try:
            access = work.app.access
            access.configure("private")
            assert not poll()
            # Use an ephemeral port so the real workstation is never contacted.
            script = (
                (h.STATIC / "hub.js")
                .read_text()
                .replace("127.0.0.1:18768", f"127.0.0.1:{work.server_port}")
            )
            page.route(
                "**/hub.js",
                lambda route: route.fulfill(body=script, content_type="text/javascript"),
            )
            page.reload()  # Install the isolated workbench URL before any navigation.
            page.get_by_text("连接工作台", exact=True).click(timeout=12000)
            page.click("#submit")
            page.wait_for_selector("#stationCheck:not(:empty)")
            assert "#" not in page.url
            check = page.inner_text("#stationCheck")
            assert not access.grants()
            request = poll()
            assert request and access.challenge(request) == check
            station_link.confirm(srv.origin, device, access, request, lambda _: check)
            page.wait_for_selector("#app")
            (grant,) = access.grants()
            assert grant["scope"] == "chat" and grant["kind"] == "private"
            assert not poll()
            page.click("#menu")
            page.click("#logout")
            page.wait_for_selector("#gate")
            assert not access.grants()
            page.goto(srv.origin)
        finally:
            work.shutdown()


def run(srv, browser):
    errors = []

    def page(width):
        p = browser.new_page(viewport={"width": width, "height": 820})
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.set_default_timeout(6000)
        p.route("http://127.0.0.1:18768/**", lambda route: route.abort())
        p.goto(srv.origin)
        return p

    a, b = page(1280), page(390)
    for p in (a, b):
        p.click("#account")
        if p == a:
            p.click("#alt")
        p.fill("#inputs input[type=text]", "模拟工作站用户")
        p.fill("#inputs input[type=password]", "example-passphrase")
        p.click("#submit")
        p.get_by_text("模拟工作站用户").wait_for()
        assert p.evaluate("document.body.scrollWidth <= innerWidth")
    a.click("#add")
    a.fill("#inputs input", "浏览器甲")
    a.click("#submit")
    a.get_by_text("浏览器甲").wait_for()
    a.click("#add")
    a.click("#alt")
    a.fill("#inputs input", "工作站乙")
    a.click("#submit")
    a.get_by_text("一次性连接码", exact=True).wait_for()
    command = a.locator("#inputs input").first.input_value()
    assert command == f"python3 start.py --station --origin {srv.origin}"
    ticket = a.locator("#inputs input").last
    a.locator("#title").filter(has_text="剩余").wait_for()
    device = station_link.call(srv.origin, "redeem", dict(invite=ticket.input_value()))
    a.click("#submit")
    a.get_by_text("工作站乙", exact=True).wait_for()
    b.get_by_text("工作站乙", exact=True).wait_for(timeout=12000)
    b.locator(".row").filter(has_text="工作站乙").locator(".online").wait_for()
    connect(srv, b, device)
    b.locator(".row").filter(has_text="工作站乙").get_by_text("移除").click()
    b.click("#submit")
    b.get_by_text("工作站乙", exact=True).wait_for(state="detached")
    a.get_by_text("工作站乙", exact=True).wait_for(state="detached", timeout=12000)
    h.publish("公告", "在线更新验证")
    b.click("[data-tab=news]")
    b.get_by_text("在线更新验证").wait_for()
    b.click("#read")
    b.locator("#dot").wait_for(state="hidden")
    b.click("[data-tab=skills]")
    b.fill("#search", "research-report")
    with b.expect_download() as file:
        b.locator("#catalog a").first.click()
    assert file.value.suggested_filename == "research-report.zip"
    b.click("[data-tab=feed]")
    b.get_by_text("暂时没有分享").wait_for()
    b.click("#share")
    b.fill("textarea", "临时测试数据")
    b.click("#submit")
    b.get_by_text("临时测试数据").wait_for()
    assert not errors, errors
    print("PASS desktop, mobile, sign-in, device approval and removal, SSE, ZIP, community")


if __name__ == "__main__":
    with (
        tempfile.TemporaryDirectory() as tmp,
        patch.object(h.community.tw, "STORE", Path(tmp)),
        h.server(0) as srv,
        sync_playwright() as pw,
    ):
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        try:
            run(srv, browser)
        finally:
            srv.stopping.set()
            browser.close()
            srv.shutdown()
