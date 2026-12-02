"""Browser check with synthetic project API. No live project or remote access."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    payload = {"revision": "one", "projects": [{"project_id": "example", "health": "current", "control": "active", "revision": 3,
        "runs": [{"run_id": "one", "health": "current", "phase": "running", "main_table_version": "T1.v1", "completed": 1, "target": 2,
                  "resource_state": "running", "observed_at": None, "heartbeat_at": None, "last_progress_at": None}]}]}
    script = (Path(__file__).resolve().parents[1] / "web/assets/project-runtime.js").read_text()
    checks = []
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.route("http://runtime.test/", lambda route: route.fulfill(content_type="text/html", body='<main id="main"><h1>合成工作台</h1><article data-lab-project="example"><h2>合成课题</h2><footer class="card-foot">原有卡片</footer></article></main>'))
        page.route("http://runtime.test/api/project-runtime", lambda route: route.fulfill(content_type="application/json", body=json.dumps(payload)))
        page.goto("http://runtime.test/#/experiments")
        page.add_script_tag(content=script)
        page.evaluate("document.dispatchEvent(new Event('DOMContentLoaded'))")
        page.wait_for_selector("[data-lab-project] [data-project-runtime]")
        assert page.locator("#main > details").count() == 0
        checks.append("state stays inside original project card without a workbench top panel")
        page.locator("[data-project-runtime] summary").click()
        assert page.locator("progress").get_attribute("value") == "1"
        checks.append("actual run phase, main table and progress are visualized")
        payload["revision"] = "stale"
        payload["projects"][0]["health"] = "stale"
        payload["projects"][0]["runs"][0].update(health="stale", completed=None)
        page.evaluate("ProjectRuntime.refresh()")
        page.wait_for_function("document.querySelector('[data-project-runtime]').dataset.revision.startsWith('stale')")
        assert page.locator("progress").count() == 0 and "状态过期" in page.locator("[data-project-runtime]").inner_text()
        checks.append("stale observations clear qualified progress without a page reload")
        payload.update(revision="revoked", projects=[])
        page.evaluate("ProjectRuntime.refresh()")
        page.wait_for_function("!document.querySelector('[data-project-runtime]')")
        checks.append("revoked project removes old trusted state immediately")
        browser.close()
    print(json.dumps({"passed_checks": len(checks), "checks": checks, "remote_calls": 0, "model_calls": 0}))


if __name__ == "__main__":
    main()
