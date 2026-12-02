"""Synthetic regression checks for the local evidence projection, not experiments."""

import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import experiment_sync as sync


def main():
    checks = []
    with tempfile.TemporaryDirectory(prefix="scitaste-sync-test-") as temp:
        root = Path(temp)
        project = root / "project"
        platform = project / "platform"
        platform.mkdir(parents=True)
        summary = project / "SUMMARY.json"
        summary.write_text(json.dumps({"metric": 0.4}))
        table = project / "MAIN_TABLE.md"
        table.write_text("# Synthetic fixture only\n")
        status = project / "STATUS.json"
        status.write_text(json.dumps({"status": "running"}))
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
        ref = lambda p: {
            "path": str(p),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
        receipt = {
            "schema_version": 1,
            "project_id": "example",
            "event_id": "one",
            "run_id": "run-one",
            "kind": "main_result",
            "status": "completed",
            "receipt_revision": 1,
            "main_table": {"id": "T1", "version": "v1", "source": ref(table)},
            "finding": "Synthetic fixture; not a scientific result.",
            "claim_impact": "Synthetic evidence only.",
            "claim_ids": ["C1"],
            "evidence": [ref(summary)],
            "measurements": [
                {
                    "method": "candidate",
                    "task": "fixture",
                    "metric": "score",
                    "value": 0.4,
                    "evidence_index": 0,
                    "pointer": "/metric",
                }
            ],
            "next_action": {
                "state": "proposed",
                "description": "Synthetic proposal, not execution.",
            },
        }
        record = root / "receipt.json"
        with patch.multiple(
            sync,
            REGISTRY=registry,
            DATABASE=root / "sync.sqlite",
            REPORT=root / "report",
        ):
            sync.scan_once()
            assert sync.snapshot()["events"] == []
            checks.append("fresh integration never fabricates experimental results")
            sync.watch_run("example", "run-watch", str(status))
            assert sync.snapshot()["events"] == []
            status.write_text(json.dumps({"status": "completed"}))
            sync.scan_once()
            assert sync.snapshot()["events"][0]["sync_state"] == "awaiting_review"
            checks.append("terminal file change automatically appears pending review")
            record.write_text(json.dumps(receipt))
            sync.record("example", record)
            assert sync.snapshot()["events"][0]["sync_state"] == "awaiting_review"
            checks.append("job completion alone cannot qualify main-table evidence")
            receipt["review"] = {
                "status": "accepted",
                "reviewer": "Synthetic fixture reviewer",
                "reviewed_at": "2026-10-16T00:00:00Z",
            }
            receipt["receipt_revision"] = 2
            record.write_text(json.dumps(receipt))
            sync.record("example", record)
            event = next(e for e in sync.snapshot()["events"] if e["event_id"] == "one")
            assert (
                event["sync_state"] == "main_ready"
                and event["measurements"][0]["value"] == 0.4
            )
            count = len(sync.snapshot()["events"])
            sync.scan_once()
            assert len(sync.snapshot()["events"]) == count
            checks.append("reviewed source-bound measurements synchronize idempotently")
            summary.write_text(json.dumps({"metric": 0.5}))
            sync.scan_once()
            event = next(e for e in sync.snapshot()["events"] if e["event_id"] == "one")
            assert event["sync_state"] == "stale"
            checks.append("changed source invalidates prior main-table qualification")
            summary.unlink()
            sync.scan_once()
            event = next(e for e in sync.snapshot()["events"] if e["event_id"] == "one")
            assert event["sync_state"] == "stale" and not event["measurements"]
            checks.append("missing evidence removes previously qualified value")
            summary.write_text(json.dumps({"metric": -0.2}))
            receipt["evidence"] = [ref(summary)]
            receipt["measurements"][0]["value"] = -0.2
            receipt["receipt_revision"] = 3
            record.write_text(json.dumps(receipt))
            sync.record("example", record)
            event = next(e for e in sync.snapshot()["events"] if e["event_id"] == "one")
            assert event["measurements"][0]["value"] == -0.2
            checks.append("negative results are retained without winner filtering")
            receipt["measurements"][0]["value"] = 0.99
            try:
                sync.validate(sync.projects()[0], receipt)
            except ValueError:
                checks.append("fabricated measurement fails its JSON-pointer binding")
            else:
                raise AssertionError("Unbound value accepted")
            outside = root / "outside.json"
            outside.write_text("{}")
            try:
                sync.source(sync.projects()[0], ref(outside))
            except ValueError:
                checks.append("evidence cannot escape the registered project root")
            else:
                raise AssertionError("Outside source accepted")
            private = project / "selected_labels_sealed.json"
            private.write_text("{}")
            try:
                sync.source(sync.projects()[0], ref(private))
            except ValueError:
                checks.append("sealed targets and raw prediction sources are blocked")
            else:
                raise AssertionError("Sealed input accepted")
            good = json.loads(record.read_text())
            summary.write_text(json.dumps({"metric": -0.3}))
            sync.scan_once()
            summary.write_text(json.dumps({"metric": -0.2}))
            sync.scan_once()
            event = next(e for e in sync.snapshot()["events"] if e["event_id"] == "one")
            assert event["sync_state"] == "main_ready"
            checks.append(
                "restored source restores current projection without duplicating history"
            )
            for terminal in ["failed", "completed"]:
                status.write_text(json.dumps({"status": terminal}))
                sync.scan_once()
            notice = next(
                e for e in sync.snapshot()["events"] if e["run_id"] == "run-watch"
            )
            assert notice["status"] == "completed"
            checks.append("status cycles retain the most recent terminal state")
            folder = platform / "progress/events"
            before = sync.snapshot()["revision"]
            (folder / "bad.json").write_text("[]")
            invalid = {**good, "event_id": "bad-review", "review": None}
            (folder / "bad-review.json").write_text(json.dumps(invalid))
            health = sync.scan_once()
            assert len(health["errors"]) == 2 and sync.snapshot()["revision"] != before
            checks.append(
                "malformed objects are isolated and health changes invalidate UI revision"
            )
            (folder / "bad.json").unlink()
            (folder / "bad-review.json").unlink()
            with patch.object(sync, "MAX_RECEIPTS", 1):
                health = sync.scan_once()
                assert any(e["scope"] == "capacity" for e in health["errors"])
                assert all(
                    e["sync_state"] == "unavailable" for e in sync.snapshot()["events"]
                )
            checks.append(
                "capacity overflow is visible and hides unverified cached qualifications"
            )
            sync.scan_once()
            config = platform / "progress/watch.json"
            old_config = config.read_bytes()
            config.unlink()
            config.symlink_to(outside)
            try:
                sync.watch_run("example", "another", str(status))
            except ValueError:
                checks.append(
                    "watch configuration cannot follow an outside symbolic link"
                )
            else:
                raise AssertionError("Outside configuration accepted")
            config.unlink()
            config.write_bytes(old_config)
            registry_body = registry.read_bytes()
            registry.write_text(json.dumps({"schema_version": 1, "projects": []}))
            assert sync.snapshot()["events"] == [] and sync.snapshot()["projects"] == []
            assert not any(
                e.get("project_id")
                for e in sync.snapshot()["observer"].get("errors", [])
            )
            checks.append(
                "revoking registration removes private events and health identities from API"
            )
            registry.write_bytes(registry_body)
            # Terminal notifications are durable receipts, not SQLite-only side effects.
            sync.DATABASE.unlink()
            sync.scan_once()
            assert any(e["run_id"] == "run-watch" for e in sync.snapshot()["events"])
            checks.append(
                "automatic terminal receipts reconstruct after presentation cache removal"
            )
            status2 = project / "STATUS_TWO.json"
            status2.write_text(json.dumps({"status": "running"}))
            sync.watch_run("example", "run-two", str(status2))
            status.unlink()
            status2.write_text(json.dumps({"status": "completed"}))
            sync.scan_once()
            assert any(e["run_id"] == "run-two" for e in sync.snapshot()["events"])
            checks.append("missing old watch does not block later run completion")
            status2.write_text(json.dumps({"status": "running"}))
            sync.scan_once()
            status2.write_text(json.dumps({"status": "failed"}))
            with patch.object(sync, "persist_receipt", side_effect=OSError("fixture")):
                sync.scan_once()
            sync.scan_once()
            assert any(
                e["run_id"] == "run-two" and e["status"] == "failed"
                for e in sync.snapshot()["events"]
            )
            checks.append(
                "temporary receipt write failure retries unchanged terminal state"
            )
            (folder / "broken.json").write_text("{")
            sync.scan_once()
            assert all(
                e["sync_state"] == "unavailable" and not e["measurements"]
                for e in sync.snapshot()["events"]
            )
            checks.append("unreadable receipt cannot preserve cached qualified values")
            (folder / "broken.json").unlink()
            sync.scan_once()
            with sync.connect() as db:
                db.execute(
                    "INSERT OR REPLACE INTO health VALUES('observer',?)",
                    (sync.encoded({"last_error": "fixture"}),),
                )
            assert all(
                e["sync_state"] == "unavailable" and not e["measurements"]
                for e in sync.snapshot()["events"]
            )
            checks.append("global observer failure withdraws cached qualification")
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "real_experiments": 0,
                "model_calls": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
