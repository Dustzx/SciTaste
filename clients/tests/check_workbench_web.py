"""Isolated browser integration. Run from the application root."""

from playwright.sync_api import sync_playwright
from station_fixture import station

with station() as (w, srv, tid, Model):
    url = "http://127.0.0.1:" + str(srv.server_port)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", lambda exc: print("JS ERROR", exc))
        page.set_default_timeout(18000)
        page.goto(url)

        def post(q, origin=url, token=""):
            return page.request.post(
                url + "/api", data=q, headers={"Origin": origin, "X-Session": token}
            )

        assert post(dict(op="tools")).status == 401
        code = w.issue()
        assert post(dict(op="pair", code=code), "http://untrusted.example").status == 403
        page.fill("#code", code)
        page.click("#pair button")
        page.wait_for_selector("#list button")
        assert post(dict(op="pair", code=code)).status == 401
        manager = w.Access(w.HOME)
        manager.configure("private")
        reader = browser.new_page()
        reader.goto(url)
        reader.fill("#code", manager.issue("private", "read"))
        reader.click("#pair button")
        reader.wait_for_selector("#list button")
        assert not reader.locator("#send").is_visible()
        reader.click("#list button")
        reader.wait_for_selector("article.assistant")
        other = reader.evaluate("sessionStorage.token")
        for op in ("send", "stop", "status"):
            assert post(dict(op=op, tool="codex", scope="chat"), token=other).status == 403
        access = post(dict(op="access"), token=other).json()
        assert access["pairing"]["scope"] == "read"
        assert manager.revoke(access["pairing"]["id"])
        assert post(dict(op="list", tool="codex"), token=other).status == 401
        reader.reload()
        reader.wait_for_selector("#gate")
        reader.close()
        manager.configure("local")
        print("PASS two browser sessions, private read-only, denied writes, individual revoke")
        page.click("#list button")
        page.wait_for_selector("article.assistant")
        assert page.evaluate("sessionStorage.current") == tid
        sent = []
        page.on(
            "request",
            lambda req: (
                sent.append(req.post_data_json)
                if req.method == "POST" and req.post_data_json.get("op") == "send"
                else None
            ),
        )
        page.fill("#text", "继续原对话")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert page.evaluate("sessionStorage.current") == tid
        token = page.evaluate("sessionStorage.token")
        assert post(sent[0], token=token).json()["id"] == tid
        assert post(dict(sent[0], text="different"), token=token).status == 409
        page.click("#new")
        page.fill("#text", "新对话")
        page.click("#send")
        page.locator("#status").filter(has_text="已完成").wait_for()
        assert page.evaluate("sessionStorage.current") != tid
        assert page.locator("article img").count() == 0
        page.fill("#text", "草稿")
        page.reload()
        page.wait_for_selector("article.assistant")
        assert page.input_value("#text") == "草稿"
        assert Model.calls == 3
        page.fill("#text", "停止测试")
        page.click("#send")
        assert Model.blocked.wait(10)
        page.reload()
        page.locator("#send").filter(has_text="停止").click()
        page.wait_for_timeout(2400)
        print("post-stop", page.inner_text("#status"), page.inner_text("#send"), flush=True)
        page.locator("#status").filter(has_text="已停止").wait_for()
        Model.release.set()
        assert Model.calls == 4
        print("PASS live refresh, stop, no duplicate start")
        page.set_viewport_size(dict(width=390, height=800))
        assert page.evaluate("document.body.scrollWidth<=390")
        page.click("#menu")
        page.click("#logout")
        page.wait_for_selector("#gate")
        assert post(dict(op="tools"), token=token).status == 401
        browser.close()
        print(
            "PASS pairing, isolation, original thread, new thread, safe rendering, refresh, draft, narrow layout and logout"
        )
