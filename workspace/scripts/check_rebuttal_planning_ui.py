"""Synthetic cross-review matrix, readiness and priority interaction checks."""

import json
from pathlib import Path

from check_rebuttal_priorities import fixture
from playwright.sync_api import sync_playwright
from rebuttal_priorities import build


def main():
    body, reviewers = fixture()
    for r in reviewers:
        r["label"] = "Reviewer " + r["id"]
    for node in body["evidence"]:
        node.update(
            title=node["id"],
            answer_basis="Specific factual support",
            limits="Known scientific limit",
            locator="Record 1",
            source_sha256="example-sha",
            kind="existing_record",
        )
    for item in body["items"]:
        item.update(
            title=item["code"] + " actual request",
            category="weakness",
            numbering="original",
            original_text="Actual reviewer request",
            translation="原始意见",
            source_line_1based=3,
            related_ids=[],
            strategy="Answer this reviewer specifically",
            public_answer_basis="Known support",
            internal_note="Internal audit",
            next_action="Existing material only",
        )
        for part in item["parts"]:
            part.update(
                request="Specific subquestion",
                missing="Full empirical evidence still missing",
            )
    body["planning"] = build(body, reviewers, [])
    body["coverage"] = {"mapped": 5, "expected": 5, "parts": 5, "unmapped": []}
    body["changed_sources"] = []
    project = {
        "project_id": "example",
        "rebuttal": {"reviewers": reviewers, "issue_map": body},
    }
    root = Path(__file__).resolve().parents[1] / "web/assets"
    html = '<html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/app.css"><link rel="stylesheet" href="/rebuttal-graph.css"><script src="/rebuttal-graph.js" defer></script><script src="/fixture.js" defer></script><body><main></main></body></html>'
    js = (
        "window.example="
        + json.dumps(project)
        + ';document.querySelector("main").innerHTML=RebuttalGraph.render(example);'
    )
    errors, checks = [], []
    with sync_playwright() as engine:
        browser = engine.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 1050}, reduced_motion="reduce"
        )

        def route(req):
            path = req.request.url.split("plan.test", 1)[1]
            if path == "/":
                req.fulfill(
                    body=html,
                    content_type="text/html",
                    headers={
                        "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'"
                    },
                )
            elif path == "/fixture.js":
                req.fulfill(body=js, content_type="text/javascript")
            else:
                req.fulfill(
                    body=(root / path.lstrip("/")).read_text(),
                    content_type="text/css"
                    if path.endswith(".css")
                    else "text/javascript",
                )

        page.route("http://plan.test/**", route)
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto("http://plan.test/")
        page.wait_for_selector(".rg-matrix")
        assert (
            page.locator(".rg-queue-list button").first.get_attribute("data-rg-task")
            == "shared"
        )
        assert "覆盖轮次 1" in page.locator(".rg-queue-list button").first.inner_text()
        checks.append("visible priority queue starts with balanced shared evidence")
        assert "Confidence 5" in page.locator('[data-rg-reviewer="r2"]').inner_text()
        assert "1.25" in page.locator('[data-rg-reviewer="r1"]').inner_text()
        checks.append(
            "reviewer cards expose actual confidence and different transparent weights"
        )
        page.locator('.rg-matrix [data-rg-issue="r2-W1"]').click()
        assert (
            page.locator('[data-rg-reviewer="r2"]').get_attribute("aria-selected")
            == "true"
        )
        assert "r1 W1" in page.locator(".rg-crosslinks").inner_text()
        checks.append(
            "matrix cells navigate across reviewers and reveal reverse evidence links"
        )
        page.locator('.rg-crosslinks [data-rg-issue="r1-W1"]').click()
        assert (
            page.locator('[data-rg-reviewer="r1"]').get_attribute("aria-selected")
            == "true"
        )
        checks.append(
            "cross-review opinion links retain independent response selection"
        )
        page.locator('.rg-queue-list [data-rg-task="control"]').click()
        assert page.locator('[data-rg-task-detail="control"]').count() == 1
        assert "W2" in page.locator(".rg-selected-head").inner_text()
        checks.append(
            "selecting a priority task connects its acceptance criterion and missing source graph"
        )
        page.locator('[data-rg-reviewer="r2"]').click()
        page.locator("[data-rg-filter]").select_option("minimum-ready")
        assert page.locator(".rg-opinion-grid button").count() == 1
        assert "完整证据仍待补" in page.locator(".rg-readiness").inner_text()
        assert "限定回复有据" in page.locator(".rg-readiness").inner_text()
        checks.append(
            "qualified minimum readiness remains separate from absent full empirical evidence"
        )
        page.locator(".rg-subquestions button").click()
        assert "Only acknowledge" in page.locator(".rg-minimum-contract").inner_text()
        checks.append(
            "each subquestion exposes its minimum criterion and qualification"
        )
        page.locator("[data-rg-all-tasks]").click()
        assert page.locator(".rg-matrix tbody tr").count() == 3
        checks.append("single-review work is accessible alongside shared tasks")
        for width in (320, 390, 768, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.evaluate(
                "() => document.documentElement.scrollWidth <= innerWidth + 1"
            )
        assert not errors, errors
        checks.append(
            "matrix scroll stays inside mobile page with strict CSP and no browser error"
        )
        browser.close()
    print(
        json.dumps(
            {"passed_checks": len(checks), "checks": checks, "external_calls": 0}
        )
    )


if __name__ == "__main__":
    main()
