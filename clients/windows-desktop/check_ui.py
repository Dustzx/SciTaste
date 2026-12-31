"""Run in the application root with the same isolated model as the web suite."""

import json
import os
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
    import linux_accounts as accounts

    local_home = accounts.ROOT.parent / "windows"
    local_home.mkdir(mode=0o700)
    source = accounts.ROOT / "fixture" / "codex" / "config.toml"
    (local_home / "config.toml").write_text(source.read_text())
    env = dict(
        PATH=os.environ["PATH"],
        HOME=str(local_home),
        XDG_CONFIG_HOME=str(local_home),
        CODEX_HOME=str(local_home),
        CODEX_SQLITE_HOME=str(local_home),
        SCITASTE_TEST_LOCAL="isolated",
    )
    with subprocess.Popen(
        [str(build / "fixture"), str(srv.server_port)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=env,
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
        page.locator("article.assistant + .message-actions").first.get_by_text("引用").click()
        assert page.input_value("#text").startswith("【引用 · AI 回复，仅作上下文】")
        page.fill("#text", "")
        assert page.evaluate("sessionStorage.current") == tid
        assert page.locator(".brand img").first.evaluate("e=>e.naturalWidth>0")
        assert rpc("", '{"op":"standalone"}')["status"] == 409

        # Another desktop advances the same thread while the linked window is idle.
        with w.chat.Session("fixture", lambda *_: None) as second:
            cwd = next(row[2] for row in w.desktop_accounts.chats() if row[0] == tid)
            second.chat(tid, cwd, page.evaluate("base"), "Linux 端新增一轮")
        page.locator("article.user").filter(has_text="Linux 端新增一轮").wait_for()
        assert page.evaluate("sessionStorage.current") == tid
        assert page.locator("article.assistant").count() == 2
        page.fill("#text", "请检查实验记录")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert model.calls == 3 and page.evaluate("sessionStorage.current") == tid
        page.reload()
        page.wait_for_selector("article.assistant")
        assert page.locator("article img").count() == 0
        page.fill("#text", "草稿留在原会话")
        with w.chat.Session("fixture", lambda *_: None) as second:
            second.chat(tid, cwd, page.evaluate("base"), "外部更新与草稿")
        page.evaluate("syncThreads()")
        page.wait_for_selector("#sync.pending")
        assert page.input_value("#text") == "草稿留在原会话" and page.is_disabled("#send")
        page.click("#sync")
        page.locator("article.user").filter(has_text="外部更新与草稿").wait_for()
        assert page.input_value("#text") == "草稿留在原会话" and page.is_enabled("#send")
        page.click("#new")
        page.fill("#text", "新建会话")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert model.calls == 5 and page.evaluate("sessionStorage.current") != tid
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
        page.click("#local")
        page.screenshot(path=build / "local.png")
        page.click("#openLocal")
        page.wait_for_selector("#app")
        assert page.locator("#list button").count() == 0
        assert "本机" in page.inner_text("#access")
        assert rpc("login|demo-host|2222", '{"op":"prepare"}')["status"] == 409
        page.click("#modelLoad")
        page.wait_for_selector("#model")
        page.select_option("#model", index=1)
        page.set_input_files("#files", [here / "ui/brand.png"] * 2)
        page.wait_for_selector("#tray button:nth-child(2)")
        page.fill("#text", "仅本机对话")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert not page.locator("#tray button").count()
        assert model.last_request["model"] == page.input_value("#model")
        local_id = page.evaluate("sessionStorage.current")
        assert local_id and local_id != tid
        page.reload()
        page.wait_for_selector("article.assistant")
        assert "仅本机对话" in page.inner_text("#messages")
        page.fill("#text", "继续本机对话")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert local_id == page.evaluate("sessionStorage.current")
        assert local_id not in {i[0] for i in w.desktop_accounts.chats()}
        page.fill("#text", "停止本地回复")
        page.click("#send")
        # Keep the exposed Go bridge running while waiting for the mock request.
        for _ in range(240):
            if model.blocked.is_set():
                break
            page.wait_for_timeout(50)
        assert model.blocked.is_set(), page.inner_text("#status")
        page.locator("#send").filter(has_text="停止").click()
        page.locator("#status").filter(has_text="已停止").wait_for()
        model.release.set()
        assert model.calls == 8
        page.click("#logout")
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
            "PASS Windows UI + Go bridge + real app-server isolated mock: pairing, resume, reload, new, read-only, revoke, remote sync, isolated local create & resume"
        )


if __name__ == "__main__":
    from station_fixture import station

    with station(block_on=8) as (w, srv, tid, model):
        check(w, srv, "http://127.0.0.1:" + str(srv.server_port), tid, model)
