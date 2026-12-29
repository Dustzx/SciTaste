"""Paired UI with an isolated app server and a loopback model."""

from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from station_fixture import station

with station() as (w, srv, tid, model), sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 360, "height": 720})
    page.set_default_timeout(15000)
    page.on("pageerror", lambda e: print("JS", e))
    page.goto("http://127.0.0.1:" + str(srv.server_port))
    page.fill("#code", w.issue())
    page.click("#pair button")
    page.wait_for_selector("#attach")
    page.click("#modelLoad")
    page.wait_for_selector("#model")
    choice = page.locator("#model option").nth(1).get_attribute("value")
    page.select_option("#model", choice)
    if page.is_visible("#effort"):
        page.select_option("#effort", index=1)
    page.fill("#text", "检查图片")
    page.set_input_files("#files", [Path("workbench/brand.png")] * 2)
    page.wait_for_selector("#tray button:nth-child(2)")
    assert not page.evaluate("JSON.stringify(sessionStorage).includes('data:image')")
    page.set_input_files(
        "#files", {"name": "data.csv", "mimeType": "text/csv", "buffer": b"index,size\n1,2"}
    )
    expect(page.locator("#text")).to_have_value("检查图片\n\n【附件 · data.csv】\nindex,size\n1,2")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.evaluate("openThread(threads[0].id)")
    assert not page.locator("#tray button").count()
    page.evaluate("openThread('')")
    page.wait_for_selector("#tray button:nth-child(2)")
    assert page.input_value("#model") == choice
    page.click("#send")
    page.locator("#status").filter(has_text="已完成").wait_for()
    print(page.inner_text("#status"), flush=True)
    assert not page.locator("#tray button").count() and model.calls == 2
    assert model.last_request["model"] == choice
    assert (
        sum(
            i.get("type") == "input_image"
            for msg in model.last_request["input"]
            for i in msg.get("content", [])
            if isinstance(i, dict)
        )
        == 2
    )
    print("PASS model, two images, text attachment, responsive layout and draft isolation")
    browser.close()
