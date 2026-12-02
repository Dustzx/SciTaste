"""Isolated completion-to-visual-evidence check. Synthetic metadata; no models."""

import argparse
import hashlib
import json
import os
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--runtime-python", required=True)
    args = parser.parse_args()
    scripts = args.workspace.resolve() / "scripts"
    checks, errors, mutations = [], [], []
    with tempfile.TemporaryDirectory(prefix="scitaste-sync-ui-") as tmp:
        root = Path(tmp)
        project = root / "project"
        project.mkdir()
        platform = project / "platform"
        platform.mkdir()
        status = project / "STATUS.json"
        status.write_text(json.dumps({"status": "running"}))
        summary = project / "SUMMARY.json"
        summary.write_text(json.dumps({"score": -0.2}))
        table = project / "MAIN_TABLE.md"
        table.write_text("# Synthetic fixture only\n")
        registry = root / "registry.json"
        registry.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "projects": [
                        {
                            "project_id": "example",
                            "report_id": "Synthetic example",
                            "source_root": str(project),
                            "integration_dir": str(platform),
                        }
                    ],
                }
            )
        )
        env = {
            k: v
            for k, v in os.environ.items()
            if not any(
                word in k.upper() for word in ("API_KEY", "TOKEN", "PASSWORD", "SECRET")
            )
        }
        env.update(
            SCITASTE_REPORT_ROOT=str(root / "report"),
            SCITASTE_SYNC_REGISTRY=str(registry),
            SCITASTE_SYNC_DATABASE=str(root / "sync.sqlite"),
        )
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        base = f"http://127.0.0.1:{port}"
        code = (
            "import sys;sys.path.insert(0,sys.argv[1]);import serve_web as w;"
            "from scitaste_bridge import ExperimentBridge;"
            "w.BRIDGE=ExperimentBridge(sys.argv[2]);"
            "sys.argv=['serve_web','--port',sys.argv[3]];w.main()"
        )

        def cli(*values):
            subprocess.run(
                [args.runtime_python, str(scripts / "experiment_sync.py"), *values],
                env=env,
                check=True,
                capture_output=True,
                timeout=30,
            )

        def wait_for(predicate, timeout=45):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                if predicate():
                    return
                time.sleep(0.2)
            raise AssertionError("Timed out waiting for passive synchronization")

        def ready():
            try:
                with urlopen(base + "/api/health", timeout=2) as response:
                    return response.status == 200
            except OSError:
                return False

        cli(
            "watch-run",
            "--project",
            "example",
            "--run",
            "run-one",
            "--status",
            "STATUS.json",
        )
        with (root / "server.log").open("w") as log:
            server = subprocess.Popen(
                [args.runtime_python, "-c", code, str(scripts), str(root), str(port)],
                env=env,
                stdout=log,
                stderr=log,
            )
            try:
                wait_for(ready, 15)
                # Temporary native metadata lets us test the real existing card renderer.
                with urlopen(base + "/api/experiments/status") as response:
                    csrf = json.load(response)["csrf_token"]
                with urlopen(
                    Request(
                        base + "/api/experiments/fastresearch/projects",
                        data=json.dumps(
                            {
                                "project_id": "example",
                                "title": "Synthetic example",
                                "research_direction": "Isolated UI fixture",
                            }
                        ).encode(),
                        headers={
                            "Content-Type": "application/json",
                            "X-FastResearch-CSRF": csrf,
                        },
                        method="POST",
                    )
                ) as response:
                    assert response.status == 201
                with sync_playwright() as engine:
                    browser = engine.chromium.launch(headless=True)
                    page = browser.new_page(viewport={"width": 1440, "height": 1000})
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.on(
                        "request",
                        lambda r: (
                            mutations.append(r.url)
                            if r.method not in {"GET", "HEAD"}
                            else None
                        ),
                    )
                    page.goto(base + "/#/progress")
                    panel = page.locator("[data-experiment-sync]")
                    panel.wait_for(timeout=30000)
                    assert panel.locator("[data-sync-event]").count() == 0
                    checks.append("initial page does not invent historical completions")
                    status.write_text(json.dumps({"status": "completed"}))
                    page.wait_for_function(
                        "()=>document.querySelector('[data-experiment-sync]')?.innerText.includes('已完成 · 待验收')",
                        timeout=50000,
                    )
                    checks.append(
                        "real passive observer and visible-page refresh show terminal pending review"
                    )
                    ref = lambda p: {
                        "path": str(p),
                        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                    }
                    receipt = {
                        "schema_version": 1,
                        "project_id": "example",
                        "event_id": "score-one",
                        "receipt_revision": 1,
                        "run_id": "run-one",
                        "kind": "main_result",
                        "status": "completed",
                        "claim_ids": ["C1"],
                        "main_table": {
                            "id": "T1",
                            "version": "v1",
                            "source": ref(table),
                        },
                        "evidence": [ref(summary)],
                        "measurements": [
                            {
                                "method": "candidate",
                                "task": "synthetic",
                                "metric": "score",
                                "value": -0.2,
                                "evidence_index": 0,
                                "pointer": "/score",
                            }
                        ],
                        "finding": '<img src=x onerror="window.__syncXSS=1"> Synthetic fixture only',
                        "claim_impact": "Synthetic evidence only",
                        "next_action": {
                            "state": "proposed",
                            "description": "No execution",
                        },
                        "review": {
                            "status": "accepted",
                            "reviewer": "Synthetic fixture",
                            "reviewed_at": "2026-10-16T00:00:00Z",
                        },
                    }
                    record = root / "receipt.json"
                    record.write_text(json.dumps(receipt))
                    cli("record", "--project", "example", "--receipt", str(record))
                    page.locator('[data-sync-event="score-one"]').wait_for(
                        timeout=25000
                    )
                    assert "-0.2" in panel.locator("table").inner_text()
                    assert (
                        "T1 · v1" in panel.inner_text() and "C1" in panel.inner_text()
                    )
                    assert not page.evaluate("Boolean(window.__syncXSS)")
                    assert "已完成 · 待验收" not in panel.inner_text()
                    checks.append(
                        "reviewed negative value, table version and claim appear without reload or duplicate pending notice"
                    )
                    checks.append("receipt content renders as literal text")
                    page.goto(base + "/#/experiments")
                    card = page.locator('[data-lab-project="example"]')
                    card.wait_for(timeout=30000)
                    card.locator('[data-sync-card="example"]').wait_for(timeout=30000)
                    assert page.locator("[data-experiment-sync]").count() == 0
                    assert (
                        page.locator(".es-flow, .es-stats, .es-project-grid").count()
                        == 0
                    )
                    card.locator("[data-sync-card] > summary").click()
                    assert (
                        "-0.2" in card.inner_text() and "T1 / v1" in card.inner_text()
                    )
                    checks.append(
                        "workbench uses original project card with no duplicate top-level overview"
                    )
                    page.goto(
                        base
                        + "/#/experiments/example?origin=fastresearch&view=run-stage-explorer"
                    )
                    panel = page.locator('[data-project-sync="example"]')
                    panel.wait_for(timeout=30000)
                    assert page.locator("[data-experiment-sync]").count() == 0
                    assert panel.evaluate(
                        "el=>Boolean(el.parentElement.closest('.panel'))"
                    )
                    panel.locator(":scope > summary").click()
                    assert "-0.2" in panel.locator("table").inner_text()
                    checks.append(
                        "full receipt details belong to existing project result content"
                    )
                    assert page.evaluate(
                        "document.documentElement.scrollWidth<=innerWidth+1"
                    )
                    checks.append("desktop no horizontal overflow")
                    page.set_viewport_size({"width": 390, "height": 844})
                    assert page.evaluate(
                        "document.documentElement.scrollWidth<=innerWidth+1"
                    )
                    checks.append("mobile no horizontal overflow")
                    summary.write_text(json.dumps({"score": 0.9}))
                    page.wait_for_function(
                        "()=>document.querySelector('[data-sync-event=score-one]')?.innerText.includes('来源已变化')",
                        timeout=50000,
                    )
                    assert "-0.2" not in panel.locator("table").inner_text()
                    checks.append(
                        "source changes automatically invalidate rendered value"
                    )
                    assert not errors and not mutations, (errors, mutations)
                    checks.append(
                        "no browser errors, mutating HTTP requests or model calls"
                    )
                    browser.close()
            finally:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
    print(
        json.dumps({"passed_checks": len(checks), "checks": checks, "model_calls": 0})
    )


if __name__ == "__main__":
    main()
