"""Execution-contract checks on synthetic local files and GPU ledger. No remote calls."""

import datetime as dt
import hashlib
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import experiment_sync as sync
import project_runtime as runtime
import resource_coordinator as gpu


def main():
    checks = []

    def reject(fn):
        try:
            fn()
        except (ValueError, OSError, KeyError):
            return
        raise AssertionError("Expected rejection")

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        source = root / "project"
        platform = source / "platform"
        platform.mkdir(parents=True)
        registry = root / "projects.json"
        p = {
            "project_id": "example",
            "source_root": str(source),
            "integration_dir": str(platform),
        }
        registry.write_text(json.dumps({"schema_version": 1, "projects": [p]}))
        home = root / "resources"
        home.mkdir()
        (home / "registry.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "resources": [{"resource_id": "unit", "availability": "long_term"}],
                }
            )
        )
        (source / "PLAN.md").write_text("Synthetic authorized plan and table T1")

        def ref(name):
            return {
                "path": name,
                "sha256": hashlib.sha256((source / name).read_bytes()).hexdigest(),
            }

        def revision():
            return runtime.read(p)["revision"]

        def prepare(rid, owner="window"):
            return runtime.prepare(
                {
                    "project_id": "example",
                    "run_id": rid,
                    "owner": owner,
                    "expected_revision": revision(),
                    "main_table_version": "T1.v1",
                    "authorization_valid_until": (
                        dt.datetime.now(dt.UTC) + dt.timedelta(hours=1)
                    ).isoformat(),
                    "sources": {
                        k: ref("PLAN.md")
                        for k in ("plan", "authorization", "main_table")
                    },
                    "status_path": rid + ".json",
                    "freshness_seconds": 60,
                }
            )

        def intent(rid):
            return {
                "project_id": "example",
                "run_id": rid,
                "owner": "window",
                "allowed_resource_ids": ["unit"],
                "device_count": 1,
                "peak_memory_mb": 1024,
                "headroom_mb": 1024,
                "expected_seconds": 600,
                "buffer_seconds": 60,
                "priority": 10,
                "authorization_ref": "fixture",
                "main_table_ref": "T1.v1",
            }

        def mutate(rid, action, **extra):
            return runtime.mutate(
                {
                    "project_id": "example",
                    "run_id": rid,
                    "owner": "window",
                    "expected_revision": revision(),
                    **extra,
                },
                action,
            )

        with patch.object(sync, "REGISTRY", registry), patch.object(gpu, "HOME", home):
            assert runtime.snapshot()["projects"][0]["health"] == "uninitialized"
            reject(lambda: gpu.reserve_idle(intent("one"), refresh=True))
            assert not (home / "coordination.sqlite").exists()
            checks.append("missing prelaunch state rejects before probing or reserving")
            prepare("one")
            stale = revision()
            mutate("one", "heartbeat")
            reject(
                lambda: runtime.mutate(
                    {
                        "project_id": "example",
                        "run_id": "one",
                        "owner": "window",
                        "expected_revision": stale,
                    },
                    "heartbeat",
                )
            )
            reject(
                lambda: runtime.mutate(
                    {
                        "project_id": "example",
                        "run_id": "one",
                        "owner": "other",
                        "expected_revision": revision(),
                    },
                    "heartbeat",
                )
            )
            checks.append("CAS and owner identity prevent stale-window overwrites")
            gpu.observe(
                {
                    "resource_id": "unit",
                    "observed_at": sync.now(),
                    "machine_id": "fixture-machine",
                    "boot_id": "fixture-boot",
                    "devices": [
                        {
                            "uuid": "GPU-fixture",
                            "total_memory_mb": 8192,
                            "free_memory_mb": 8192,
                            "occupied": False,
                        }
                    ],
                    "processes": [],
                }
            )
            mutate("one", "control", control="paused")
            reject(lambda: gpu.reserve_idle(intent("one")))
            mutate("one", "control", control="active")
            (source / "PLAN.md").write_text("Changed plan")
            reject(lambda: gpu.reserve_idle(intent("one")))
            (source / "PLAN.md").write_text("Synthetic authorized plan and table T1")
            checks.append("pause and source-SHA changes block reservations")
            allocation = gpu.reserve_idle(intent("one"))
            assert not allocation["launch_allowed"] and allocation["needs_begin_launch"]
            assert runtime.read(p)["runs"]["one"]["phase"] == "reserved"
            assert gpu.reserve_idle(intent("one"))["launch_allowed"] is False
            assert mutate("one", "begin-launch")["launch_allowed"]
            reject(lambda: mutate("one", "begin-launch"))
            checks.append(
                "reservation publishes state and durable launch attempt cannot repeat"
            )
            summary = {
                "run_id": "one",
                "status": "running",
                "observed_at": sync.now(),
                "completed": 1,
                "target": 2,
                "boot_id": "fixture-boot",
                "gpu_processes": [{"pid": 42, "start_ticks": "100"}],
            }

            def publish():
                summary["observed_at"] = sync.now()
                (source / "one.json").write_text(json.dumps(summary))
                runtime.scan_once()

            publish()
            assert runtime.read(p)["runs"]["one"]["observation"]["completed"] == 1
            assert runtime.snapshot()["projects"][0]["health"] == "conflict"
            gpu.observe(
                {
                    "resource_id": "unit",
                    "observed_at": sync.now(),
                    "machine_id": "fixture-machine",
                    "boot_id": "fixture-boot",
                    "devices": [
                        {
                            "uuid": "GPU-fixture",
                            "total_memory_mb": 8192,
                            "free_memory_mb": 4096,
                            "occupied": True,
                        }
                    ],
                    "processes": [
                        {"pid": 42, "start_ticks": "100", "uuid": "GPU-fixture"}
                    ],
                }
            )
            assert runtime.snapshot()["projects"][0]["health"] == "current"
            checks.append(
                "local passive status ingestion cross-checks physical process identity"
            )
            with gpu.transaction() as db:
                body = json.loads(
                    db.execute(
                        "SELECT record FROM observations WHERE resource='unit'"
                    ).fetchone()[0]
                )
                body["processes"][0]["uuid"] = "GPU-other"
                db.execute(
                    "UPDATE observations SET record=? WHERE resource='unit'",
                    (gpu.encoded(body),),
                )
            assert runtime.snapshot()["projects"][0]["health"] == "conflict"
            body["processes"][0]["uuid"] = "GPU-fixture"
            with gpu.transaction() as db:
                db.execute(
                    "UPDATE observations SET record=? WHERE resource='unit'",
                    (gpu.encoded(body),),
                )
            checks.append(
                "matching PID on another GPU cannot prove this allocation is running"
            )
            (source / "alternate.json").write_text(
                json.dumps({**summary, "observed_at": sync.now()})
            )
            reject(lambda: mutate("one", "observe", source=ref("alternate.json")))
            checks.append(
                "manual observation cannot bypass the canonical bound summary"
            )
            progress_at = runtime.read(p)["runs"]["one"]["last_progress_at"]
            publish()
            mutate("one", "heartbeat")
            assert runtime.read(p)["runs"]["one"]["last_progress_at"] == progress_at
            checks.append(
                "heartbeats and unchanged counters never become fresh progress"
            )
            old = (dt.datetime.now(dt.UTC) - dt.timedelta(minutes=5)).isoformat()
            data = runtime.read(p)
            data["runs"]["one"]["observation"]["observed_at"] = old
            sync.atomic_write(runtime.path_for(p), sync.encoded(data).encode())
            mutate("one", "heartbeat")
            assert runtime.snapshot()["projects"][0]["health"] == "stale"
            checks.append(
                "live window heartbeat cannot mask a stale execution observation"
            )
            summary.update(status="scoring", completed=2, coverage_complete=True)
            publish()
            assert runtime.read(p)["runs"]["one"]["phase"] == "scoring"
            summary.update(status="completed", scoring_complete=False)
            publish()
            assert runtime.read(p)["runs"]["one"]["phase"] == "scoring"
            summary.update(scoring_complete=True)
            publish()
            assert runtime.read(p)["runs"]["one"]["phase"] == "completed"
            assert (
                runtime.snapshot()["projects"][0]["runs"][0]["resource_state"]
                == "reserved"
            )
            checks.append(
                "output, scoring, execution completion, scientific acceptance and GPU release stay separate"
            )
            summary.update(status="running", completed=1)
            publish()
            assert runtime.read(p)["runs"]["one"]["phase"] == "completed"
            assert runtime.snapshot()["projects"][0]["health"] == "conflict"
            checks.append(
                "terminal run cannot restart and changed source invalidates cached presentation"
            )
            prepare("two")
            prepare("three")
            rev = revision()

            def attempt(rid):
                try:
                    runtime.mutate(
                        {
                            "project_id": "example",
                            "run_id": rid,
                            "owner": "window",
                            "expected_revision": rev,
                        },
                        "heartbeat",
                    )
                    return True
                except ValueError:
                    return False

            with ThreadPoolExecutor(2) as pool:
                assert sum(pool.map(attempt, ["two", "three"])) == 1
            assert len(runtime.read(p)["runs"]) == 3
            checks.append(
                "parallel runs survive concurrent updates with one stale-writer rejection"
            )
            payload = json.dumps(runtime.snapshot())
            assert all(
                term not in payload
                for term in [
                    "GPU-fixture",
                    "fixture-machine",
                    "start_ticks",
                    "window",
                    "PLAN.md",
                    str(root),
                    "memory_mb",
                ]
            )
            assert runtime.snapshot()["projects"][0]["scheduling_eligible"] is False
            checks.append(
                "API redacts private sources, owners, devices and memory; never authorizes scheduling"
            )
            data = runtime.read(p)
            data["runs"]["two"]["launch_recorded_at"] = sync.now()
            data["runs"]["two"]["phase"] = "launch_uncertain"
            sync.atomic_write(runtime.path_for(p), sync.encoded(data).encode())
            (source / "two.json").write_text(
                json.dumps(
                    {
                        "run_id": "two",
                        "status": "completed",
                        "completed": 1,
                        "target": 1,
                        "coverage_complete": True,
                        "scoring_complete": True,
                        "observed_at": sync.now(),
                    }
                )
            )
            runtime.scan_once()
            assert runtime.read(p)["runs"]["two"]["phase"] == "completed"
            checks.append(
                "invalid earlier branch summary never blocks a later branch update"
            )
            assert runtime.path_for(p).stat().st_mode & 0o777 == 0o600
            checks.append(
                "canonical local state is written atomically with private permissions"
            )
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "remote_calls": 0,
                "model_calls": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
