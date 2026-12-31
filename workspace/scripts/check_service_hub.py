"""End-to-end checks for the service hub, with no real user sessions or data."""

import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

import service_hub as h
import station_link
from playwright.sync_api import sync_playwright


def run(srv, browser):
    errors = []

    def page(width):
        p = browser.new_page(viewport={"width": width, "height": 820})
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.set_default_timeout(6000)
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
    ticket = a.locator("#inputs input").last
    a.get_by_text("一次性连接码", exact=True).wait_for()
    station_link.call(srv.origin, "redeem", dict(invite=ticket.input_value()))
    a.click("#submit")
    a.get_by_text("工作站乙", exact=True).wait_for()
    b.reload()
    b.get_by_text("工作站乙", exact=True).wait_for()
    b.locator(".row").filter(has_text="工作站乙").get_by_text("移除").click()
    b.click("#submit")
    b.get_by_text("工作站乙", exact=True).wait_for(state="detached")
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
