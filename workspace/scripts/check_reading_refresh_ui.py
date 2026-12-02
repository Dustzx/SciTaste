"""Verify the actual shell sync keeps reading mounted until explicitly accepted."""

import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    root = Path(__file__).resolve().parents[1] / "web"
    html = re.sub(
        r"<script\b[^>]*>.*?</script>",
        "",
        (root / "index.html").read_text(),
        flags=re.DOTALL,
    )
    html = re.sub(r"<link\b[^>]*>", "", html)
    html = html.replace(
        "</head>",
        '<link rel="stylesheet" href="/assets/app.css"><script src="/fixture.js" defer></script><script src="/assets/app.js" defer></script></head>',
    )
    fixture = """window.SciTasteSkills={render:async()=>`<h1>Reading fixture</h1><section class="panel"><h2>Evidence</h2><details id="reading-details"><summary>Source details</summary><textarea id="draft">${localStorage.getItem('example-draft')||''}</textarea></details>${'<p>Evidence paragraph for reading position</p>'.repeat(100)}</section>`}; document.addEventListener('input',e=>{if(e.target.id==='draft')localStorage.setItem('example-draft',e.target.value)});"""
    registry = {
        "as_of": "2026-01-01",
        **{
            key: []
            for key in [
                "benchmarks",
                "papers",
                "results",
                "methods",
                "ideas",
                "research_candidates",
                "model_profiles",
            ]
        },
    }
    payload = {"registry": registry, "inbox": {"items": []}}
    version = [1]
    errors, mutations, checks = [], [], []
    with sync_playwright() as engine:
        browser = engine.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 950}, reduced_motion="reduce"
        )

        def serve(route):
            path = route.request.url.split("reading.test", 1)[1].split("?", 1)[0]
            if path == "/":
                route.fulfill(
                    body=html,
                    content_type="text/html",
                    headers={
                        "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'"
                    },
                )
            elif path == "/fixture.js":
                route.fulfill(body=fixture, content_type="text/javascript")
            elif path == "/api/state":
                route.fulfill(
                    body=json.dumps(payload),
                    content_type="application/json",
                    headers={"ETag": '"version-' + str(version[0]) + '"'},
                )
            elif path.startswith("/assets/") and (root / path.lstrip("/")).is_file():
                route.fulfill(
                    body=(root / path.lstrip("/")).read_bytes(),
                    content_type="text/css"
                    if path.endswith(".css")
                    else "text/javascript",
                )
            else:
                route.fulfill(status=404, body="Not found")

        page.route("http://reading.test/**", serve)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "request",
            lambda req: mutations.append(req.url) if req.method != "GET" else None,
        )
        page.goto("http://reading.test/#/skills/example")
        page.wait_for_selector("#reading-details")
        page.evaluate(
            "() => {window.keptNode=document.querySelector('#reading-details');keptNode.open=true}"
        )
        page.locator("#draft").fill("Keep this draft while reading")
        page.locator("#draft").focus()
        page.evaluate(
            '() => {document.querySelector("#draft").setSelectionRange(5,9);window.scrollTo(0,450)}'
        )
        top = page.evaluate("scrollY")
        await_sync = "async () => {await sync(false)}"
        page.evaluate(await_sync)
        assert page.evaluate(
            '() => keptNode===document.querySelector("#reading-details")'
        )
        assert (
            page.locator("#sync-button").get_attribute("data-pending-update") == "false"
        )
        checks.append("unchanged background check leaves the existing document mounted")
        version[0] = 2
        page.evaluate(await_sync)
        assert page.evaluate(
            '() => keptNode===document.querySelector("#reading-details")'
        )
        assert page.locator("#reading-details").get_attribute("open") is not None
        assert page.locator("#draft").input_value() == "Keep this draft while reading"
        assert page.evaluate("() => document.activeElement.id") == "draft"
        assert (
            page.evaluate('() => document.querySelector("#draft").selectionStart') == 5
        )
        assert abs(page.evaluate("scrollY") - top) < 2
        assert "有更新" in page.locator("#sync-button").inner_text()
        checks.append(
            "changed background data announces availability without losing focus, selection, open sections, draft or scroll"
        )
        page.evaluate("async () => {await sync(true)}")
        assert not page.evaluate(
            '() => keptNode===document.querySelector("#reading-details")'
        )
        assert page.locator("#reading-details").get_attribute("open") is not None
        assert page.locator("#draft").input_value() == "Keep this draft while reading"
        assert abs(page.evaluate("scrollY") - top) < 2
        assert (
            page.locator("#sync-button").get_attribute("data-pending-update") == "false"
        )
        checks.append(
            "explicit sync loads the new version while restoring open sections, saved draft and reading position"
        )
        page.evaluate(
            '() => {window.keptNode=document.querySelector("#reading-details")}'
        )
        page.evaluate(await_sync)
        assert page.evaluate(
            '() => keptNode===document.querySelector("#reading-details")'
        )
        checks.append(
            "accepted revision is remembered without another background replacement"
        )
        version[0] = 3
        page.evaluate(await_sync)
        version[0] = 2
        page.evaluate(await_sync)
        assert (
            page.locator("#sync-button").get_attribute("data-pending-update") == "false"
        )
        checks.append("reverted source clears an obsolete update notification")
        page.set_viewport_size({"width": 390, "height": 900})
        assert page.evaluate(
            "() => document.documentElement.scrollWidth <= innerWidth+1"
        )
        assert not errors and not mutations, (errors, mutations)
        checks.append(
            "mobile shell and strict CSP remain usable with read-only network calls"
        )
        browser.close()
    print(
        json.dumps(
            {"passed_checks": len(checks), "checks": checks, "external_calls": 0}
        )
    )


if __name__ == "__main__":
    main()
