from test_mobile import Mobile
import threading
from playwright.sync_api import sync_playwright

test = Mobile()
test.setUp()
test.s.agents["qwen"] = test.s.agents["acp"].fresh()
test.s.locks["qwen"] = threading.Lock()
try:
    with sync_playwright() as w:
        browser = w.chromium.launch()
        for width in [320, 390, 430]:
            p = browser.new_page(
                viewport={"width": width, "height": 740}, is_mobile=True, has_touch=True
            )
            p.set_default_timeout(3500)
            p.goto("http://127.0.0.1:" + str(test.s.server_port))
            p.fill("#key", "invalid")
            p.tap("#login button")
            p.wait_for_selector("#error:not(:empty)")
            p.fill("#key", test.s.auth.decode()[7:])
            p.tap("#login button")
            p.fill("textarea", "<b>测试</b>")
            p.tap("#compose button")
            p.wait_for_selector("article:not(.mine)")
            assert not p.locator("article b").count()
            p.tap(".own button:text('编辑')")
            assert p.input_value("textarea") == "<b>测试</b>"
            p.tap("article:not(.mine) + .message-actions button:text('引用')")
            assert p.input_value("textarea").endswith("【本次消息】\n<b>测试</b>")
            p.fill("textarea", "draft")
            p.select_option("select", "codex")
            assert not p.input_value("textarea")
            p.tap("#models")
            p.select_option("#model", "fixture")
            p.select_option("#effort", "low")
            p.set_input_files("#files", ["web/icon.png"] * 2)
            p.wait_for_selector("#tray button:nth-child(2)")
            p.fill("textarea", "ask")
            p.tap("#compose button")
            p.wait_for_selector("article:not(.mine)")
            assert p.inner_text("article:not(.mine)") == "t"
            p.set_input_files("#files", ["web/icon.png"])
            p.wait_for_selector("#tray button")
            p.select_option("#platform", "qwen")
            assert p.input_value("#platform") == "codex"
            p.tap("#tray button")
            p.fill("textarea", "接续草稿")
            p.select_option("#platform", "qwen")
            assert p.input_value("textarea") == "接续草稿"
            assert p.inner_text("article.mine") == "ask"
            p.tap("#compose button")
            assert "ask" in p.inner_text("#preview")
            p.tap("#dismiss")
            assert p.input_value("textarea") == "接续草稿"
            p.tap("#compose button")
            p.tap("#approve")
            p.wait_for_selector("article:text('操作未授权a')")
            p.select_option("#platform", "codex")
            assert p.locator("#messages small").all_text_contents() == ["Codex", "Qwen Code"]
            p.fill("textarea", "切回")
            p.tap("#compose button")
            assert "接续草稿" in p.inner_text("#preview")
            p.tap("#approve")
            p.locator("#messages small").nth(2).wait_for()
            assert p.locator("#messages small").all_text_contents() == [
                "Codex",
                "Qwen Code",
                "Codex",
            ]
            p.select_option("#platform", "shared-codex")
            p.fill("textarea", "共享测试")
            p.tap("#compose button")
            assert "ask" not in p.inner_text("#preview")
            p.tap("#dismiss")
            assert p.input_value("textarea") == "共享测试"
            p.tap("#compose button")
            p.tap("#approve")
            p.wait_for_selector("article:not(.mine)")
            p.select_option("#platform", "shared-qwen")
            p.fill("textarea", "复核")
            p.tap("#compose button")
            assert "共享测试" in p.inner_text("#preview")
            assert "ask" not in p.inner_text("#preview")
            p.select_option("#rounds", "0")
            assert p.inner_text("#preview") == "复核"
            p.select_option("#rounds", "1")
            p.tap("#approve")
            p.wait_for_selector("article:text('操作未授权a')")
            assert not test.s.agents["qwen"].session
            assert test.s.agents["codex"].session == "t"
            assert p.locator("#messages small").all_text_contents() == ["Codex", "Qwen Code"]
            p.select_option("select", "demo")
            assert p.input_value("textarea") == "draft"
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.route("**/ask", lambda r: r.fulfill(status=503, json={"error": "离线"}))
            p.tap("#compose button")
            p.wait_for_selector("#status:text('离线')")
            assert p.input_value("textarea") == "draft"
            p.on("dialog", lambda d: d.accept())
            p.tap("#reset")
            p.wait_for_selector("article", state="detached")
            p.tap("#leave")
            p.wait_for_selector("#pair")
            p.close()
            print(width, "OK")
        browser.close()
finally:
    test.tearDown()
