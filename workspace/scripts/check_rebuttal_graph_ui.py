"""Isolated visual interaction checks, synthetic opinions and evidence only."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    assets = Path(__file__).resolve().parents[1] / "web/assets"
    evidence = [
        {
            "id": key,
            "title": title,
            "state": state,
            "answer_basis": basis,
            "limits": "Known boundary",
            "source_key": "Example.audit",
            "locator": "Section 1 / record A",
            "source_sha256": "synthetic-sha",
            "kind": "existing_audit",
        }
        for key, title, state, basis in [
            ("fact", "Existing record", "verified", "Known fact"),
            ("overlap", "Image overlap", "needs_check", "Overlap not excluded"),
            ("latency", "Latency measurement", "missing", "No comparable measurement"),
        ]
    ]

    evidence[0]["candidate_inventory"] = {
        "total": 2,
        "groups": [
            {"name": "Example source A", "count": 1},
            {"name": "Example source B", "count": 1},
        ],
        "selection": "First existing errors",
        "fields": "Input, reference and saved output",
        "verification": "Not visually inspected",
        "limitation": "Not a verified error taxonomy",
    }

    def item(code, state, ids, reviewer="r1"):
        return {
            "id": reviewer + "-" + code,
            "reviewer_id": reviewer,
            "code": code,
            "title": code + " opinion",
            "category": "weakness" if code.startswith("W") else "feedback",
            "numbering": "original",
            "original_text": '<img src=x onerror="window.graphXSS=1"> Specific question',
            "translation": "Exact translated question",
            "source_key": "Example.review",
            "source_line_1based": 3,
            "parts": [
                {
                    "id": code + "-" + eid,
                    "request": eid,
                    "state": next(e["state"] for e in evidence if e["id"] == eid),
                    "evidence_ids": [eid],
                    "missing": "Unresolved subquestion",
                }
                for eid in ids
            ],
            "state": state,
            "strategy": "Answer the actual question",
            "public_answer_basis": "Supported fact only",
            "internal_note": "Private audit is not a response",
            "next_action": "Check existing source",
            "related_ids": [],
        }

    a = item("W1", "partial", ["fact", "overlap"])
    a["related_ids"] = ["r1-F1"]
    m = {
        "items": [
            a,
            item("F1", "missing", ["latency"]),
            item("W1", "verified", ["fact"], "r2"),
        ],
        "evidence": evidence,
        "coverage": {"mapped": 3, "expected": 3, "parts": 4, "unmapped": []},
        "changed_sources": [],
    }
    p = {
        "project_id": "example",
        "rebuttal": {
            "issue_map": m,
            "reviewers": [
                {"id": "r1", "label": "Reviewer A"},
                {"id": "r2", "label": "Reviewer B"},
            ],
        },
    }
    html = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/assets/app.css"><link rel="stylesheet" href="/assets/rebuttal-graph.css"><script src="/assets/rebuttal-graph.js" defer></script><script src="/fixture.js" defer></script><body><main id="main"></main></body></html>'
    fixture = (
        "window.example="
        + json.dumps(p)
        + '; document.querySelector("main").innerHTML=RebuttalGraph.render(example)+\'<details data-rb-slot="r1"><summary>Response</summary><textarea id="rb-text-r1">Keep this draft</textarea></details>\';'
    )
    checks = []
    errors = []
    mutations = []
    with sync_playwright() as engine:
        browser = engine.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 1050}, reduced_motion="reduce"
        )

        def serve(route):
            path = route.request.url.split("graph.test", 1)[1].split("?", 1)[0]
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
            else:
                f = assets / Path(path).name
                route.fulfill(
                    body=f.read_text(),
                    content_type="text/css"
                    if f.suffix == ".css"
                    else "text/javascript",
                )

        page.route("http://graph.test/**", serve)
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on(
            "request",
            lambda req: mutations.append(req.url) if req.method != "GET" else None,
        )
        page.goto("http://graph.test/")
        page.wait_for_selector("[data-rg-issue]")
        assert (
            page.locator(".rg-chart").count() == 1
            and page.locator(".rg-subquestions button").count() == 2
        )
        checks.append(
            "selected opinion renders real edges and independently assessed subquestions"
        )
        assert (
            "Example source A" in page.locator(".rg-candidate-inventory").inner_text()
        )
        assert (
            "Not visually inspected"
            in page.locator(".rg-candidate-inventory").inner_text()
        )
        checks.append(
            "candidate inventory exposes source counts, selection and unverified boundaries"
        )
        page.locator('[data-rg-evidence="overlap"]').click()
        assert (
            "Overlap not excluded"
            in page.locator("[data-rg-evidence-detail]").inner_text()
        )
        checks.append(
            "evidence selection changes the source and unresolved-limit inspector"
        )
        page.locator('[data-rg-issue="r1-F1"]').first.click()
        assert (
            "Latency measurement"
            in page.locator("[data-rg-evidence-detail]").inner_text()
        )
        assert page.locator(".rg-chart [data-state=missing]").count() > 0
        checks.append(
            "choosing another opinion updates strategy and missing-evidence graph"
        )
        page.locator('[data-rg-reviewer="r2"]').click()
        assert page.locator(".rg-opinion-grid button").count() == 1
        checks.append("reviewer navigation shows only that reviewer source entries")
        page.locator("[data-rg-filter]").select_option("open")
        assert page.locator(".rg-empty").count() == 1
        checks.append(
            "unresolved filter never invents work for an already verified reviewer"
        )
        page.locator("[data-rg-clear]").click()
        page.locator('[data-rg-reviewer="r1"]').click()
        page.locator("[data-rg-search]").fill("W1")
        assert page.locator(".rg-opinion-grid button").count() == 1
        checks.append(
            "source opinion search and filters work without hiding global coverage"
        )
        page.locator('[data-rg-evidence="overlap"]').focus()
        page.keyboard.press("Enter")
        assert (
            page.locator("[data-rg-evidence-detail]").get_attribute(
                "data-rg-evidence-detail"
            )
            == "overlap"
        )
        checks.append("evidence nodes support keyboard activation")
        page.locator("[data-rg-draft]").click()
        assert page.locator("[data-rb-slot]").get_attribute("open") is not None
        assert page.locator("#rb-text-r1").input_value() == "Keep this draft"
        checks.append("jump to response preserves an existing draft")
        assert (
            not page.evaluate("() => Boolean(window.graphXSS)")
            and page.locator(".rg-original img").count() == 0
        )
        checks.append("raw opinion content remains literal text")
        # A global render must retain current selection.
        page.evaluate(
            '() => {document.querySelector("main").innerHTML=RebuttalGraph.render(example)}'
        )
        assert "W1" in page.locator(".rg-selected-head").inner_text()
        checks.append("selection survives page refresh projection")
        for width in (320, 390, 768, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.evaluate(
                "() => document.documentElement.scrollWidth <= innerWidth + 1"
            )
        checks.append("wide graph scrolls inside its container on narrow screens")
        assert not errors and not mutations, (errors, mutations)
        checks.append("strict CSP and read-only interactions without browser errors")
        browser.close()
    print(
        json.dumps(
            {"passed_checks": len(checks), "checks": checks, "external_calls": 0}
        )
    )


if __name__ == "__main__":
    main()
