"""Isolated browser checks for the GPU dashboard; synthetic data, no remote calls."""

import argparse
import copy
import datetime as dt
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    assets = Path(__file__).resolve().parents[1] / "web" / "assets"
    now = dt.datetime(2030, 1, 1, 12, tzinfo=dt.timezone.utc)
    fresh = now.isoformat()
    payload = {
        "schema_version": 1,
        "status": "ok",
        "revision": "initial",
        "resources": [
            {
                "resource_id": "pool-a",
                "label": "通用计算池",
                "declared_kind": "GPU",
                "availability": "long_term",
                "state": "verified",
                "observed_at": fresh,
                "device_count": 2,
                "active_claims": 1,
                "efficiency": {
                    "findings": ["observed"],
                    "labels": ["已观测，沿原预算协调"],
                },
            },
            {
                "resource_id": "pool-b",
                "label": "共享计算池",
                "declared_kind": "GPU",
                "availability": "long_term",
                "state": "verified",
                "observed_at": fresh,
                "device_count": 2,
                "active_claims": 1,
                "efficiency": {
                    "findings": ["exclusive_capacity_review"],
                    "labels": ["小预算任务独占设备，待评估剩余显存共享或较小设备"],
                },
            },
            {
                "resource_id": "pool-c",
                "label": "备用计算池",
                "declared_kind": "GPU",
                "availability": "until",
                "state": "unverified",
                "observed_at": None,
                "device_count": None,
                "active_claims": 0,
            },
        ],
        "claims": [
            {
                "claim_id": "run-a",
                "resource_id": "pool-a",
                "project_id": "example-a",
                "run_id": "synthetic-evaluation-a",
                "state": "running",
                "reserved_until": now.timestamp() + 3600,
            },
            {
                "claim_id": "run-b",
                "resource_id": "pool-b",
                "project_id": "example-b",
                "run_id": "synthetic-evaluation-b",
                "state": "reserved",
                "reserved_until": now.timestamp() + 1800,
            },
        ],
        "queue": [
            {
                "request_id": "queue-c",
                "resource_id": "pool-a",
                "project_id": "example-c",
                "run_id": "synthetic-evaluation-c",
                "priority": 10,
            }
        ],
    }
    payload["resources"][0]["hardware"] = {
        "devices": [
            {
                "slot": 0,
                "index": 3,
                "name": "Synthetic GPU",
                "total_memory_mb": 16384,
                "free_memory_mb": 12288,
                "used_memory_mb": 4096,
                "gpu_utilization_percent": 0,
            }
        ],
        "host": {
            "cpu_utilization_percent": 12.5,
            "logical_cpu_count": 8,
            "memory_total_mb": 32768,
            "memory_available_mb": 24576,
        },
    }
    initial = copy.deepcopy(payload)
    shell = '<div class="page-title"><h1>模型与资源</h1></div><section class="panel"><article data-lab-project="example-a"><h2>示例项目</h2><footer class="card-foot">原有卡片</footer></article></section>'
    html = (
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link rel="stylesheet" href="/assets/app.css">'
        '<link rel="stylesheet" href="/assets/resource-coordination.css">'
        '<link rel="stylesheet" href="/assets/research-supervision.css">'
        '<script src="/assets/resource-coordination.js" defer></script>'
        '<script src="/assets/research-supervision.js" defer></script>'
        f'<body><main id="main">{shell}</main></body></html>'
    )
    checks, errors, requests = [], [], []
    failure, calls = False, 0

    def check(condition, label):
        assert condition, label
        checks.append(label)

    def serve(route):
        nonlocal calls
        request = route.request
        requests.append((request.method, request.url))
        url = urlsplit(request.url)
        assert url.netloc == "dashboard.test", "Unexpected external request"
        if url.path == "/api/resource-coordination":
            calls += 1
            route.fulfill(
                status=503 if failure else 200,
                content_type="application/json",
                body=json.dumps(payload),
            )
        elif url.path == "/api/research-supervisor":
            route.fulfill(
                json={
                    "revision": "disabled",
                    "state": "disabled",
                    "projects": [],
                    "tasks": [],
                }
            )
        elif url.path.startswith("/assets/"):
            file = assets / Path(url.path).name
            route.fulfill(
                body=file.read_text(),
                content_type="text/css" if file.suffix == ".css" else "text/javascript",
            )
        elif url.path == "/":
            route.fulfill(
                body=html,
                content_type="text/html",
                headers={
                    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'"
                },
            )
        else:
            route.fulfill(status=404)

    with sync_playwright() as engine:
        browser = engine.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 1150}, reduced_motion="reduce"
        )
        page.route("**/*", serve)
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on(
            "console",
            lambda message: (
                errors.append(message.text)
                if message.type == "error" and "Content Security Policy" in message.text
                else None
            ),
        )
        page.clock.install(time=now)
        failure = True
        page.goto("http://dashboard.test/#/resources")
        page.wait_for_selector("[data-rc-alert]:visible")
        check(
            "尚未取得有效台账" in page.locator("[data-rc-content]").inner_text()
            and page.locator(".rc-metrics").count() == 0,
            "initial connection failure shows unavailable state instead of invented zero counts",
        )
        failure = False
        page.evaluate("() => ResourceCoordination.refresh()")
        page.wait_for_selector(".rc-resource")
        page.wait_for_selector("[data-supervisor-view]")
        hardware = page.locator('[data-rc-resource="pool-a"] .rc-hardware')
        check(
            "GPU 3" in hardware.inner_text()
            and "4.0 GiB / 16.0 GiB" in hardware.inner_text()
            and "12.5%" in hardware.inner_text()
            and "8 逻辑核" in hardware.inner_text(),
            "per-device memory and host CPU readings render with explicit units",
        )
        check(
            hardware.locator("meter").count() == 3
            and "GPU计算 0.0%" in hardware.inner_text(),
            "memory, CPU and RAM meters preserve measured zero utilization",
        )

        check(
            page.locator(".rc-resource").count() == 3
            and page.locator(".rc-task").count() == 3,
            "resources and all three task phases render from the ledger",
        )
        check(
            "—" in page.locator('[data-rc-resource="pool-c"]').inner_text()
            and "暂无观测" in page.locator('[data-rc-resource="pool-c"]').inner_text(),
            "unknown hardware remains unknown, never labelled idle",
        )
        check(
            page.locator('[data-rc-metric="attention"] strong').inner_text() == "02",
            "low-memory exclusive-use diagnosis is promoted alongside stale or unknown observations",
        )
        check(
            "非显卡占用率" in page.locator(".rc-sidebar").inner_text(),
            "task distribution is not presented as measured GPU utilization",
        )
        page.evaluate(
            "() => { window.keptSupervisor = document.querySelector('[data-supervisor-view]'); }"
        )

        # Virtual time exercises actual automatic polling, not a manual-only refresh.
        payload["claims"][1]["state"] = "running"
        payload["revision"] = "transition"
        before = calls
        page.clock.run_for(31000)
        page.wait_for_function(
            "() => document.querySelectorAll('[data-lane=running] .rc-task').length === 2"
        )
        check(
            calls > before
            and "已预约 → 运行登记" in page.locator(".rc-events").inner_text(),
            "automatic polling moves tasks and records actual state transitions",
        )
        check(
            page.evaluate(
                "() => window.keptSupervisor === document.querySelector('[data-supervisor-view]')"
            ),
            "dashboard updates preserve the separate management component",
        )
        count = page.locator(".rc-events li").count()
        page.evaluate("() => ResourceCoordination.refresh()")
        check(
            page.locator(".rc-events li").count() == count,
            "unchanged snapshots do not invent activity",
        )

        page.locator('[data-rc-resource="pool-a"]').click()
        check(
            page.locator(".rc-task").count() == 2,
            "resource selection filters task bindings",
        )
        page.locator('[data-rc-metric="running"]').click()
        check(
            page.locator(".rc-lane").count() == 1
            and page.locator(".rc-task").count() == 1,
            "status and resource filters combine",
        )
        page.locator('[data-rc-detail="run-a"] summary').click()
        page.wait_for_function(
            "() => document.querySelector('[data-rc-detail=run-a]').open"
        )
        page.evaluate(
            "shell => { document.querySelector('#main').innerHTML = shell; }", shell
        )
        page.wait_for_selector(".rc-resource")
        check(
            page.locator('[data-rc-resource="pool-a"]').get_attribute("aria-pressed")
            == "true"
            and page.locator('[data-rc-detail="run-a"]').get_attribute("open")
            is not None,
            "page-level re-render preserves filters and expanded details",
        )
        page.locator('[data-rc-action="clear"]').click()

        page.locator('[data-rc-action="pause"]').click()
        before = calls
        page.clock.run_for(120000)
        check(
            calls == before and "已暂停" in page.locator("[data-rc-feed]").inner_text(),
            "pause stops dashboard polling without touching research tasks",
        )
        check(
            "观测过期" in page.locator('[data-rc-resource="pool-a"]').inner_text(),
            "device observations expire even while dashboard refresh is paused",
        )
        page.locator('[data-rc-action="refresh"]').click()
        page.wait_for_function(
            "() => !document.querySelector('[data-rc-action=refresh]').disabled"
        )
        check(
            calls > before and "已暂停" in page.locator("[data-rc-feed]").inner_text(),
            "manual refresh works while automatic refresh is paused",
        )

        failure = True
        page.evaluate("() => ResourceCoordination.refresh()")
        check(
            page.locator("[data-rc-alert]").is_visible()
            and "上次快照" in page.locator("[data-rc-alert]").inner_text()
            and page.locator(".rc-task").count() == 3,
            "connection failure retains and explicitly marks the last good snapshot",
        )
        failure = False
        payload["status"] = "unavailable"
        page.evaluate("() => ResourceCoordination.refresh()")
        check(
            page.locator("[data-rc-alert]").is_visible(),
            "HTTP success with unavailable ledger stays degraded",
        )
        payload["status"] = "ok"
        payload["claims"] = payload["claims"][:1]
        payload["revision"] = "removed"
        page.evaluate("() => ResourceCoordination.refresh()")
        check(
            not page.locator("[data-rc-alert]").is_visible()
            and "离开活动台账" in page.locator(".rc-events").inner_text()
            and "台账连接已恢复" in page.locator(".rc-events").inner_text(),
            "recovery reconciles removed claims without claiming experiment success",
        )

        payload.clear()
        payload.update(copy.deepcopy(initial))
        payload["resources"][0]["label"] = '<img src=x onerror="window.dashboardXSS=1">'
        payload["claims"][0]["run_id"] = "run-" + "a" * 200
        payload["revision"] = "escape"
        page.evaluate("() => ResourceCoordination.refresh()")
        check(
            not page.evaluate("() => Boolean(window.dashboardXSS)")
            and page.locator(".rc-resource img").count() == 0,
            "resource names are rendered as literal text",
        )
        for width in (320, 390, 768, 1280, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            check(
                page.evaluate(
                    "() => document.documentElement.scrollWidth <= innerWidth + 1"
                ),
                f"no horizontal overflow at {width}px with long run IDs",
            )

        payload.clear()
        payload.update(copy.deepcopy(initial))
        payload["revision"] = "preview"
        page.evaluate("() => ResourceCoordination.refresh()")
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=True)
            page.locator("[data-resource-coordination]").screenshot(
                path=str(args.screenshots / "desktop.png")
            )
            page.set_viewport_size({"width": 390, "height": 844})
            page.locator("[data-resource-coordination]").screenshot(
                path=str(args.screenshots / "mobile.png")
            )

        page.evaluate(
            "() => { location.hash = '#/experiments/example-a?view=resources'; }"
        )
        page.evaluate(
            "shell => { document.querySelector('#main').innerHTML = shell; }", shell
        )
        page.wait_for_selector(".rc-project .rc-task")
        check(
            page.locator(".rc-project .rc-task").count() == 1
            and page.locator(".rc-metrics").count() == 0,
            "project resources view contains only that project's tasks",
        )
        page.evaluate("() => { location.hash = '#/experiments'; }")
        page.evaluate(
            "shell => { document.querySelector('#main').innerHTML = shell; }", shell
        )
        page.wait_for_selector("[data-gpu-binding]")
        check(
            page.locator("[data-resource-coordination]").count() == 0,
            "workbench remains card-based with no extra dashboard at its top",
        )

        payload.update(revision="empty", resources=[], claims=[], queue=[])
        page.evaluate("() => { location.hash = '#/resources'; }")
        page.evaluate(
            "shell => { document.querySelector('#main').innerHTML = shell; }", shell
        )
        page.evaluate("() => ResourceCoordination.refresh()")
        page.wait_for_function(
            "() => document.querySelectorAll('.rc-task').length === 0"
        )
        check(
            page.locator(".rc-empty").count() >= 3
            and not page.locator("[data-rc-alert]").is_visible(),
            "empty installations show honest empty states",
        )
        check(
            not errors and all(method == "GET" for method, _ in requests),
            "strict CSP, no browser errors, and only read-only HTTP requests",
        )
        browser.close()
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "remote_calls": 0,
                "gpu_launches": 0,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
