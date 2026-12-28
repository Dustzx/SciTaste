"""Run in the application root with the same isolated model as the web suite."""

import json
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root))
# Share the mock and clean login setup, without ever loading the real account.
sys.path.insert(0, str(root / "tests"))


def check(w, srv, url, tid, model):
    from playwright.sync_api import sync_playwright

    build = root / ".local/windows-build"
    with subprocess.Popen(
        [str(build / "fixture"), str(srv.server_port)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as fixture, sync_playwright() as pw:

        def rpc(host, raw):
            fixture.stdin.write(json.dumps([host, raw]) + "\n")
            fixture.stdin.flush()
            return json.loads(fixture.stdout.readline())

        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1130, "height": 735})
        page.expose_function("invokeFixture", rpc)
        page.add_init_script(
            "window.go={main:{Client:{Call:(...args)=>window.invokeFixture(...args)}}}"
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_default_timeout(15000)
        page.route(
            "**/*",
            lambda route: (
                route.fulfill(
                    path=str(here / "ui" / (route.request.url.split("/")[-1] or "index.html"))
                )
                if route.request.url.startswith(url)
                else route.abort()
            ),
        )
        page.goto(url)
        page.wait_for_selector("#connectNow:enabled")
        page.screenshot(path=build / "signin.png")
        assert page.locator("#code").is_hidden()
        page.select_option("#transport", "key")
        page.fill("#host", "demo-host")
        page.click("#connectNow")
        page.click("#back")
        page.select_option("#transport", "login")
        page.fill("#port", "2222")
        page.fill("#host", "demo-host")
        page.click("#connectNow")
        page.wait_for_selector("#code")
        page.screenshot(path=build / "pairing.png")
        page.fill("#code", "wrong")
        page.click("#pairNow")
        page.locator("#err").filter(has_text="配对码").wait_for()
        assert not page.input_value("#code")
        srv.app.access.configure("private")
        page.fill("#code", srv.app.access.issue("private", "chat"))
        page.click("#pairNow")
        page.wait_for_selector("#list button")
        assert page.evaluate("sessionStorage.token") == "connected"
        assert "私有工作站" in page.inner_text("#access")
        page.click("#list button")
        page.wait_for_selector("article.assistant")
        assert page.evaluate("sessionStorage.current") == tid
        page.fill("#text", "请检查实验记录")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert model.calls == 2 and page.evaluate("sessionStorage.current") == tid
        page.reload()
        page.wait_for_selector("article.assistant")
        assert page.locator("article img").count() == 0
        page.click("#new")
        page.fill("#text", "新建会话")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert model.calls == 3 and page.evaluate("sessionStorage.current") != tid
        page.screenshot(path=build / "conversation.png")
        page.click("#logout")
        page.wait_for_selector("#gate")
        page.select_option("#transport", "forward")
        page.click("#connectNow")
        page.fill("#code", srv.app.access.issue("local", "read"))
        page.click("#pairNow")
        page.wait_for_selector("#viewOnly")
        assert page.locator("#send").is_hidden()
        for grant in srv.app.access.grants():
            srv.app.access.revoke(grant["id"])
        page.click("#refresh")
        page.wait_for_selector("#gate")
        page.evaluate(
            "window.go.main.Client.Call=async()=>({status:200,body:JSON.stringify({ssh:false})})"
        )
        page.evaluate("detect()")
        page.wait_for_selector("#missing")
        assert page.is_disabled("#connectNow")
        page.select_option("#transport", "forward")
        assert not page.is_disabled("#connectNow")
        assert not errors, errors
        browser.close()
        fixture.stdin.close()
        fixture.wait(timeout=5)
        print(
            "PASS Windows UI + Go bridge + real app-server isolated mock: pairing, resume, reload, new, read-only, revoke"
        )


if __name__ == "__main__":
    from station_fixture import station

    with station() as (w, srv, tid, model):
        check(w, srv, "http://127.0.0.1:" + str(srv.server_port), tid, model)
