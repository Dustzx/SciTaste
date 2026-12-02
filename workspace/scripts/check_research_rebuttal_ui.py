"""Isolated response-draft browser checks with synthetic reviews only."""

import json
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    assets = Path(__file__).resolve().parents[1] / "web/assets"
    p = {
        "project_id": "example",
        "rebuttal": {
            "workspace_sha256": "fixture-v1",
            "venue": "Example",
            "venue_year": 2030,
            "submission_id": "example",
            "rules": {
                "deadline_aoe": "2030-10-31T23:59:59-12:00",
                "response_character_limit": 1500,
                "confidential_character_limit": None,
                "basis": "Synthetic supplied rules",
            },
            "artifacts": [],
            "concerns": [],
            "reviewers": [
                {
                    "id": "r1",
                    "label": "Reviewer one",
                    "rating": 5,
                    "confidence": 3,
                    "review_english": '<img src=x onerror="window.rbXSS=1">',
                    "review_chinese": "原始整理",
                    "concern_ids": [],
                },
                {
                    "id": "ai",
                    "label": "AI Reviewer",
                    "kind": "ai",
                    "review_english": "Synthetic AI review",
                    "concern_ids": [],
                },
            ],
            "source_keys": [],
            "workflow": [],
            "skill_status": "Not registered",
        },
    }
    p["rebuttal"]["reviewers"][0]["working_response_material"] = {
        "text": 'Source-only material <img src=x onerror="window.rbXSS=1">',
        "source_key": "Example.audit",
    }
    p["rebuttal"]["latest_update"] = {
        "title": "Evidence audit updated",
        "summary": "Existing artifacts only",
        "main_table_note": "Frozen results unchanged",
    }
    p["rebuttal"]["evidence_updates"] = [
        {
            "title": "Control lineage",
            "status": "Partially verified",
            "summary": "Remaining fairness gap",
            "source_key": "Example.audit",
        }
    ]
    p["rebuttal"]["reporting_corrections"] = {
        "title": "Reporting correction",
        "columns": ["Source", "Corrected", "Overall"],
        "rows": [["Synthetic", 1.25, 2.50]],
        "note": "Existing outputs regrouped",
    }
    p["rebuttal"]["evidence_tables"] = [
        {
            "title": "Exact comparison intervals",
            "figure_url": "/assets/rebuttal-figures/example/cost.png",
            "figure_caption": "Observed cost, not a speedup claim",
            "columns": ["Source", "Difference", "Interval"],
            "rows": [["Example A", "+1.00", "[-1.00, 3.00]"]],
            "note": "Sample uncertainty only",
            "source_key": "Example.interval",
        }
    ]
    p["rebuttal"]["evidence_cases"] = {
        "title": "Existing input visual audit",
        "summary": "Assistant inspection only; localization remains unknown",
        "source_key": "Example.visual_audit",
        "cases": [
            {"case_id": "example-1", "audit_title": "Ambiguous answer options",
             "image_url": "/assets/rebuttal-cases/example/input.png",
             "question": "Which label?", "gt_answer": "B", "correct": False,
             "observation": "Two options share the same text",
             "prediction": '<img src=x onerror="window.rbXSS=1">',
             "limits": "No attention claim", "inspection_transform": "Original image bytes"},
            {"case_id": "example-2", "image_url": "https://outside.invalid/input.png"}
        ]
    }
    html = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/assets/app.css"><link rel="stylesheet" href="/assets/research-rebuttal.css"><script src="/assets/research-rebuttal.js" defer></script><script src="/fixture.js" defer></script><body><main id="main"></main></body></html>'
    fixture = (
        "const example="
        + json.dumps(p)
        + ';document.getElementById("main").innerHTML=ResearchRebuttal.render(example);'
    )
    checks, errors, mutations = [], [], []
    with sync_playwright() as engine:
        browser = engine.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 1000}, accept_downloads=True
        )

        def serve(route):
            path = route.request.url.split("response.test", 1)[1].split("?", 1)[0]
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
            elif path in {"/assets/rebuttal-cases/example/input.png", "/assets/rebuttal-figures/example/cost.png"}:
                route.fulfill(body=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0WQAAAAASUVORK5CYII="), content_type="image/png")
            else:
                f = assets / Path(path).name
                route.fulfill(
                    body=f.read_text(),
                    content_type="text/css"
                    if f.suffix == ".css"
                    else "text/javascript",
                )

        page.route("http://response.test/**", serve)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "request", lambda r: mutations.append(r.url) if r.method != "GET" else None
        )
        page.goto("http://response.test/")
        page.wait_for_selector(".rb-workspace")
        assert "Exact comparison intervals" in page.locator("main").inner_text()
        assert "[-1.00, 3.00]" in page.locator("main").inner_text()
        checks.append(
            "additional source-bound interval tables render without replacing frozen results"
        )
        assert page.locator(".rb-evidence-figure img").count() == 1
        assert "Observed cost" in page.locator(".rb-evidence-figure").inner_text()
        assert page.locator("[data-rb-cases]").count() == 1
        page.locator("[data-rb-cases] > summary").click()
        assert page.locator("[data-rb-case]").count() == 2
        assert page.locator("[data-rb-cases] img").count() == 1
        assert page.locator("[data-rb-cases] img").get_attribute("loading") == "lazy"
        assert page.locator("[data-rb-case] pre img").count() == 0
        assert not page.evaluate("() => Boolean(window.rbXSS)")
        assert "No attention claim" in page.locator("[data-rb-cases]").inner_text()
        checks.append("source-bound cases show images, original answers and uncertainty without external image loads or HTML execution")
        page.wait_for_selector("[data-rb-text]")
        assert page.locator("[data-rb-slot]").count() == 3
        assert "2030/11/1 19:59:59" in page.locator(".rb-deadline").inner_text()
        checks.append(
            "separate human, AI and confidential slots with correct Beijing deadline"
        )
        assert page.locator("[data-rb-evidence-update]").count() == 1
        assert (
            "Partially verified"
            in page.locator("[data-rb-evidence-update]").inner_text()
        )
        assert "1.25" in page.locator(".research-table").first.inner_text()
        checks.append(
            "new evidence and reporting corrections appear separately from frozen submission data"
        )
        text = page.locator('[data-rb-id="r1"]')
        slot = page.locator('[data-rb-slot="r1"]')
        download = slot.locator("[data-rb-download]")
        assert download.is_disabled()
        assert text.input_value() == ""
        material = page.locator("[data-rb-source-material]")
        assert material.count() == 1
        material.locator("summary").click()
        assert "Source-only material" in material.inner_text()
        assert material.locator("img").count() == 0
        assert text.input_value() == "" and download.is_disabled()
        checks.append("source working material is escaped, separately readable and never overwrites the browser editor")
        text.fill("A" * 1500)
        assert not download.is_disabled()
        text.fill("A" * 1501)
        assert download.is_disabled() and "超出" in slot.inner_text()
        checks.append(
            "each response independently enforces the exact character boundary"
        )
        text.fill("See https://example.org/material")
        assert download.is_disabled()
        text.fill("See www.example.org")
        assert download.is_disabled()
        checks.append("external materials links block draft export")
        text.fill(
            "Evidence is in the submitted paper, Table 2.\nWe clarify the stated limitation."
        )
        assert not download.is_disabled()
        with page.expect_download() as pending:
            download.click()
        assert "r1" in pending.value.suggested_filename
        checks.append("valid internal draft is downloadable as plain text")
        page.reload()
        page.wait_for_selector('[data-rb-id="r1"]')
        assert page.locator('[data-rb-id="r1"]').input_value().startswith("Evidence is")
        checks.append("browser-local draft survives reload without a conference write")
        page.locator(".rb-original summary").first.click()
        assert page.locator(".rb-original img").count() == 0 and not page.evaluate(
            "() => Boolean(window.rbXSS)"
        )
        checks.append("review source text is escaped literally")
        for width in (320, 390, 768, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.evaluate(
                "() => document.documentElement.scrollWidth <= innerWidth + 1"
            )
        checks.append("desktop and narrow-screen layouts have no horizontal overflow")
        assert not errors and not mutations, (errors, mutations)
        checks.append("strict CSP works and no submission or mutation request occurs")
        browser.close()
    print(
        json.dumps(
            {"passed_checks": len(checks), "checks": checks, "external_calls": 0}
        )
    )


if __name__ == "__main__":
    main()
