"""Test personal theming, account/visitor interactions and explicit adoption in a disposable store."""

import shutil
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import taste_workflow as tw
from playwright.sync_api import sync_playwright
from serve_web import Handler


class Silent(Handler):
    def log_message(self, *args):
        pass


def check():
    root = Path(__file__).resolve().parents[1]
    with (
        tempfile.TemporaryDirectory() as tmp,
        sync_playwright() as pw,
    ):
        tw.STORE = Path(tmp)
        server = ThreadingHTTPServer(("127.0.0.1", 0), Silent)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}/#/"
        browser = pw.chromium.launch(
            executable_path=shutil.which("google-chrome") or None
        )
        errors = []

        def page(width):
            p = browser.new_page(viewport={"width": width, "height": 900})
            p.set_default_timeout(30000)
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.on("dialog", lambda d: d.accept())
            p.goto(base + "community")
            p.wait_for_selector(".cm-place")
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            return p

        def signin(p, name, action="register"):
            p.click("[data-cm=" + action + "]")
            p.fill("[name=name]", name)
            p.fill("[name=password]", "local browser test fixture")
            p.click(".cm-dialog [type=submit]")
            p.wait_for_selector(".cm-account")
            assert p.inner_text(".cm-account b") == name
            if action == "register":
                p.click(".cm-dialog .is-actions [data-cm=cancel]")

        def confirm(p):
            p.click(".cm-dialog [type=submit]")

        def newstyle(p):
            p.click("#st-user")
            p.click('[data-choice="0-1"]')
            p.click('[data-choice="4-3"]')

        try:
            a = page(1380)
            assert a.locator("#sidebar").evaluate("el=>el.inert")
            a.click("#menu-toggle")
            a.click("#side-pin")
            a.reload()
            a.wait_for_selector("body.side-fixed .cm")
            a.click("#side-pin")
            assert a.locator("#sidebar").evaluate("el=>el.inert")
            newstyle(a)
            a.keyboard.press("Escape")
            a.wait_for_selector('html[data-studio="0"]')
            newstyle(a)
            a.click(".st-dialog .st-main")
            a.reload()
            a.wait_for_selector('html[data-studio="1"] .cm-layer')
            a.locator("canvas").focus()
            before = a.locator(".cm-self").get_attribute("style")
            a.keyboard.press("ArrowRight")
            a.wait_for_function(
                'old=>document.querySelector(".cm-self").getAttribute("style")!==old',
                arg=before,
            )
            a.get_by_role("button", name="装扮工坊").click()
            a.wait_for_selector(".st-dialog")
            a.keyboard.press("Escape")
            signin(a, "岛上甲")
            assert a.locator(".cm-place").count() == 7
            a.click("[data-cm=follow]")
            a.wait_for_selector('.cm-scene[data-zoom="2.10"]')
            a.click("[data-cm=home]")
            a.click('[data-place="4"]')
            a.wait_for_selector('.rm-view[data-room="4"]')
            assert not a.locator("dialog[open]").count()
            a.click("[data-room-act=social]")
            a.wait_for_selector(".is-district")
            a.keyboard.press("Escape")
            a.click("[data-room-act=gray]")
            a.wait_for_selector("canvas.rm-gray")
            a.click('[data-station="0"]')
            a.wait_for_selector("[data-state=retry]")
            for n, j in enumerate((1, 2, 0)):
                a.click(f'[data-station="{j}"]')
                a.wait_for_function(
                    'n=>document.querySelectorAll(".rm-bench.is-lit").length===n',
                    arg=n + 1,
                )
            a.wait_for_selector('.rm-passport [data-route-room="4"].is-stamp')
            a.click("[data-cm=roles]")
            a.click("[data-cm=create]")
            a.fill(".cm-dialog [name=name]", "岛上丙")
            a.select_option('[data-part="0"]', "2")
            confirm(a)
            a.wait_for_selector('.cm-account:has-text("岛上丙")')
            assert not a.locator(".rm-passport .is-stamp").count()
            a.click("[data-cm=roles]")
            a.click('.rc-roles button:has-text("岛上甲")')
            a.wait_for_selector('.rm-passport [data-route-room="4"].is-stamp')
            a.click("[data-room-act=exit]")
            a.wait_for_selector(".cm-place")
            a.click("[data-cm=visit]")
            confirm(a)
            a.wait_for_selector("[data-cm=leave]")
            b = page(390)
            b.wait_for_selector(".cm-person:not(.cm-self)")
            assert b.locator("html").get_attribute("data-studio") == "0"
            signin(b, "岛上乙")
            a.click("[data-cm=say]")
            a.fill("[name=saying]", "看展吗")
            confirm(a)
            b.wait_for_selector(".cm-person:not(.cm-self) em")
            a.click('[data-place="0"]')
            a.wait_for_selector(".rm-stage")
            b.wait_for_selector(".cm-person:not(.cm-self)", state="detached")
            b.goto(base + "community?room=0")
            b.wait_for_selector(".rm-visitor")
            assert b.inner_text(".rm-visitor span") == "岛上甲"
            b.click(".rm-visitor")
            b.click("[data-cm=greet]")
            a.click("[data-cm=leave]")
            b.wait_for_selector(".rm-visitor", state="detached")
            a.click("[data-room-act=back]")
            b.click("[data-room-act=back]")
            a.wait_for_selector(".cm-place")
            b.wait_for_selector(".cm-place")
            a.click("[data-cm=post]")
            a.fill(".cm-dialog textarea", "测试例子 <b>保持同一尺度</b>")
            confirm(a)
            a.wait_for_selector(".cm-dialog blockquote")
            assert not a.locator(".cm article").count()
            confirm(a)
            a.wait_for_selector(".cm article")
            b.wait_for_selector(".cm article")
            assert not b.locator(".cm-person:not(.cm-self)").count()
            assert not b.locator(".cm article p b").count()
            b.click("[data-cm=thread]")
            b.fill("textarea", "需要保持输入相同")
            confirm(b)
            b.locator(".cm-replies").get_by_text("需要保持输入相同").wait_for()
            b.keyboard.press("Escape")
            b.click("[data-cm=borrow]")
            b.wait_for_selector(".tp-dialog")
            assert not b.is_checked(".tp-dialog [name=all]")
            assert b.locator(".tp-dialog [name=project]").input_value() == ""
            b.fill(".tp-dialog [name=project]", "only-local-project")
            b.check(".tp-dialog [name=stages][value=figure]")
            b.fill(".tp-dialog textarea", "对照图使用同一尺度")
            b.click(".tp-dialog button.solid")
            b.wait_for_selector(".tp-dialog", state="hidden")
            b.goto(base + "my-taste")
            b.wait_for_selector("[data-tp=share]")
            assert "借鉴自 岛上甲" in b.inner_text(".tp-stack")
            b.click("[data-tp=share]")
            confirm(b)
            assert "only-local-project" not in b.inner_text(".cm-dialog")
            b.keyboard.press("Escape")
            b.goto(base + "community")
            b.wait_for_selector(".cm-account")
            a.wait_for_selector('[data-cm=thread]:has-text("讨论 1")')
            assert a.locator("article").count() == 1
            a.click("[data-cm=remove]")
            a.wait_for_selector(".cm-empty")
            b.wait_for_selector(".cm-empty")
            a.click("[data-cm=booth]")
            a.locator(".cm-slot").nth(6).click()
            a.fill("[name=label]", "样例摊")
            a.fill("[name=title]", "案例排版")
            a.fill("[name=rule]", "图注说明两幅图的唯一差别")
            a.fill("[name=output]", "局部灰度对照")
            import io

            from PIL import Image

            out = io.BytesIO()
            Image.new("RGB", (16, 16), "#6687ab").save(out, "PNG")
            a.set_input_files(
                "[name=asset]",
                {
                    "name": "sample.png",
                    "mimeType": "image/png",
                    "buffer": out.getvalue(),
                },
            )
            confirm(a)
            a.wait_for_selector(".is-output img")
            assert not a.locator(".cm-real").count()
            confirm(a)
            a.wait_for_selector(".cm-real")
            b.click(".cm-real")
            b.wait_for_selector(".cm-dialog .is-output img")
            b.wait_for_function(
                'document.querySelector(".cm-dialog .is-output img").naturalWidth===16'
            )
            assert "局部灰度对照" in b.inner_text(".cm-dialog")
            b.keyboard.press("Escape")
            a.click(".cm-real")
            a.click("[data-cm=relocate]")
            a.locator(".cm-slot").nth(3).click()
            confirm(a)
            a.wait_for_selector(".cm-dialog", state="hidden")
            a.click("[data-cm=booth]")
            a.click("[data-cm=pack]")
            b.wait_for_selector(".cm-real", state="detached")
            assert b.locator("article").count() == 1
            a.click("[data-cm=remove]")
            b.wait_for_selector(".cm-empty")
            b.click("[data-cm=logout]")
            b.wait_for_selector("[data-cm=login]")
            signin(b, "岛上乙", "login")
            b.goto(base + "my-taste")
            b.wait_for_selector("[data-tp=share]")
            assert "对照图使用同一尺度" in b.inner_text(".tp-stack")
            a.goto(base + "my-taste")
            a.wait_for_selector(".rp-hero")
            assert not a.locator("[data-tp=share]").count()
            a.click("[data-cm=starters]")
            a.click("[data-ps=one]")
            a.click('[data-ps=pick][data-i="1"]')
            a.click('[data-ps=tab][data-i="3"]')
            a.click("[data-ps=one]")
            a.click("[data-ps=review]")
            assert a.locator(".ps-rule").count() == 2
            a.fill(".ps-dialog [name=project]", "temporary-study")
            a.click(".ps-dialog [type=submit]")
            a.wait_for_selector(".ps-dialog", state="hidden")
            a.wait_for_selector("[data-tp=share]")
            assert a.locator("[data-tp=share]").count() == 2
            assert "叙事建筑师" in a.inner_text(".tp-stack")
            assert not errors, errors
            print(
                "PASS isolated desktop/mobile, pinned navigation, stage, keyboard, two accounts, presence, preview, replies, attribution, withdrawal, local copy login, speech, landmark, mixed starter, publish/move/visit/pack exhibit, role switch, indoor presence, stamps"
            )
        finally:
            browser.close()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    check()
