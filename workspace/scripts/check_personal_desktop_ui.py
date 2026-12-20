"""Isolated browser checks for the researcher profile, custom desktop and workspaces."""

from pathlib import Path
import sys, tempfile, threading, shutil
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(root / "scripts"))
import taste_workflow as tw
from serve_web import Handler


class Silent(Handler):
    def log_message(self, *args):
        pass


def main():
    with (
        tempfile.TemporaryDirectory() as tmp,
        sync_playwright() as pw,
    ):
        tw.STORE = Path(tmp).resolve()
        server = ThreadingHTTPServer(("127.0.0.1", 0), Silent)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        b = pw.chromium.launch(
            executable_path=shutil.which("google-chrome") or None, headless=True
        )
        p = b.new_page(viewport={"width": 1440, "height": 945})
        p.set_default_timeout(8000)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.on(
            "console",
            lambda e: print("console", e.text[:120]) if e.type == "error" else None,
        )
        base = "http://127.0.0.1:" + str(server.server_port) + "/"

        def goto(path, selector):
            p.goto(base + "#/" + path)
            p.wait_for_selector(selector)

        def shot(name):
            p.wait_for_timeout(230)
            print("layout", name)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")

        def click(path):
            p.locator(path).first.click()

        def text(s):
            p.locator("#main").get_by_text(s, exact=False).first.wait_for(
                state="visible"
            )

        try:
            goto("my-taste", ".rp-hero")
            shot("hero")
            click('.rp-rows [data-dim="2"]')
            click("[data-tp=sample]")
            assert p.locator("[name=dimension]").input_value() == "证据标准"
            assert p.is_checked("[name=stages][value=protocol]")
            p.fill("[name=project]", "demo")
            click(".tp-dialog button.solid")
            text("生效版本 1")
            for i in [0, 1, 4, 4, 5, 6]:
                click(f'.rp-rows [data-dim="{i}"]')
                click("[data-tp=sample]")
                p.fill("[name=project]", "demo")
                click(".tp-dialog button.solid")
                p.wait_for_selector(".tp-dialog", state="hidden")
                p.wait_for_timeout(220)
            text("生效版本 7")
            click("[data-rp=rename]")
            p.fill(".tp-dialog input", "测试研究员")
            click(".tp-dialog button.solid")
            text("测试研究员")
            shot("played")
            click("[data-rp=list]")
            assert p.locator("[data-rule-dim]:visible").count() == 1
            click(".tp-stages button")
            assert p.locator("[data-rule-dim]:visible").count() == 7
            p.set_viewport_size({"width": 390, "height": 844})
            p.evaluate("window.scrollTo(0,0)")
            shot("rolephone")
            p.set_viewport_size({"width": 1440, "height": 900})
            click("#menu-toggle")
            click("#side-pin")
            click('#navigation a[href="#/desktop"]')
            p.wait_for_selector(".sd-page")
            shot("desktop")
            p.locator(".sd-page [data-pin=my-taste]").drag_to(
                p.locator(".sd-page [data-pin=progress]")
            )
            assert (
                p.locator("#navigation [data-pin]").first.get_attribute("data-pin")
                == "progress"
            )
            click('.sd-page a[href*="all=1"]')
            p.wait_for_selector(".sd-search input")
            p.fill(".sd-search input", "素材")
            assert p.locator(".sd-tile:visible").count() == 1
            click(".sd-page [data-desk=pin]:visible")
            p.wait_for_selector("#navigation [data-pin=figure-assets]")
            click("#navigation [data-desk=manage]")
            click("#navigation [data-id=figure-assets][data-desk=up]")
            p.reload()
            p.wait_for_selector(".sd-page")
            assert (
                p.locator("#navigation [data-pin]").nth(-2).get_attribute("data-pin")
                == "figure-assets"
            )
            click(".sd-page [data-desk=new]")
            p.fill(".sd-edit [name=title]", "论文精读室")
            p.check(".sd-edit [name=tools][value=skills]")
            p.check(".sd-edit [name=tools][value=inspiration]")
            shot("create")
            click(".sd-edit button.sd-primary")
            p.wait_for_selector("[data-space] textarea")
            p.fill("[data-space] textarea", "内容仅作测试")
            p.fill("#sd-check input", "待办 1")
            click("#sd-check button")
            p.check('[data-task="0"]')
            p.reload()
            p.wait_for_selector("[data-task]")
            assert (
                p.is_checked('[data-task="0"]')
                and p.locator("[data-space] textarea").input_value() == "内容仅作测试"
            )
            shot("workspace")
            p.set_viewport_size({"width": 390, "height": 844})
            shot("desk-phone")
            click("#menu-toggle")
            click("#navigation [data-desk=new]")
            p.fill(".sd-edit [name=title]", "入口")
            p.check(".sd-edit [name=mode][value=link]")
            p.fill(".sd-edit input[name=target]", "javascript:alert(1)")
            click(".sd-edit button.sd-primary")
            p.wait_for_selector(".sd-edit [role=alert]:not(:empty)")
            p.fill(".sd-edit input[name=target]", "#/skills/research-report")
            click(".sd-edit button.sd-primary")
            p.wait_for_selector('#navigation a[href="#/skills/research-report"]')
            click('#navigation a[href="#/skills/research-report"]')
            p.wait_for_selector("[data-skill-prepare]")
            goto("desktop?all=1", ".sd-search")
            p.on("dialog", lambda d: d.accept())
            click(".sd-page [data-desk=edit]")
            click(".sd-edit [data-desk=delete]")
            assert p.locator(".sd-page [data-desk=edit]").count() == 1
            click(".sd-page [data-desk=reset]")
            assert p.locator("#navigation [data-pin]").count() == 6
            assert p.locator(".sd-page [data-desk=edit]").count() == 1
            print("ALL OK", errors)
            assert not errors
        finally:
            print("errors", errors, p.locator("#main").inner_text()[:150])
            b.close()
            server.shutdown()


if __name__ == "__main__":
    main()
