"""Isolated supervisor/launcher lifecycle checks. Synthetic GPUs; CPU fixtures only."""

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import experiment_sync as evidence
import project_runtime as runtime
import research_supervisor as manager
import resource_coordinator as gpu


def stamp():
    return dt.datetime.now(dt.UTC).isoformat()


def main():
    checks = []
    with tempfile.TemporaryDirectory(prefix="supervisor-test-") as temp:
        root = Path(temp)
        source = root / "project"
        platform = source / "platform"
        platform.mkdir(parents=True)
        registry = root / "projects.json"
        registry.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "projects": [
                        {
                            "project_id": "example",
                            "report_id": "Synthetic example",
                            "source_root": str(source),
                            "integration_dir": str(platform),
                        }
                    ],
                }
            )
        )
        state_home = root / "supervisor"
        resources = root / "resources"
        resources.mkdir()
        (resources / "registry.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "resources": [{"resource_id": "unit", "availability": "long_term"}],
                    "storage_pools": [],
                }
            )
        )
        script = source / "fixture.py"
        script.write_text("""import json,sys
from pathlib import Path
Path(sys.argv[1]+'.json').write_text(json.dumps({'run_id':sys.argv[1],'status':'completed','progress':1,'coverage_complete':True,'boot_id':'fixture-boot','gpu_processes':[{'pid':12345,'start_ticks':'100'}]}))
""")
        env = {
            "SCITASTE_SUPERVISOR_HOME": str(state_home),
            "SCITASTE_RESOURCE_HOME": str(resources),
            "SCITASTE_SYNC_REGISTRY": str(registry),
            "SCITASTE_SYNC_DATABASE": str(root / "evidence.sqlite"),
            "SCITASTE_REPORT_ROOT": str(root / "report"),
        }
        with (
            patch.dict(os.environ, env),
            patch.object(manager, "STATE_HOME", state_home),
            patch.object(gpu, "HOME", resources),
            patch.object(evidence, "REGISTRY", registry),
            patch.object(evidence, "DATABASE", root / "evidence.sqlite"),
            patch.object(evidence, "REPORT", root / "report"),
        ):
            manager.write(
                state_home / "config.json",
                {"enabled": True, "dispatch_enabled": True, "probe_enabled": False},
            )
            manager.write(platform / "dispatch/project.json", {"mode": "active"})

            def observe(processes=None):
                gpu.observe(
                    {
                        "resource_id": "unit",
                        "observed_at": stamp(),
                        "machine_id": "unit-host",
                        "boot_id": "fixture-boot",
                        "devices": [
                            {
                                "uuid": "GPU-fixture",
                                "total_memory_mb": 16384,
                                "free_memory_mb": 12288,
                                "occupied": bool(processes),
                            }
                        ],
                        "processes": processes or [],
                    }
                )

            def contract(sid, after=None, target=1):
                return {
                    "schema_version": 1,
                    "project_id": "example",
                    "task_id": sid,
                    "run_id": sid,
                    "approval": {
                        "status": "approved",
                        "scope": "one_run",
                        "reference": "Synthetic only",
                        "valid_until": (
                            dt.datetime.now(dt.UTC) + dt.timedelta(hours=1)
                        ).isoformat(),
                    },
                    "launch": {
                        "argv": [sys.executable, str(script), sid],
                        "cwd": str(source),
                        "files": [
                            {
                                "path": str(p),
                                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                            }
                            for p in [Path(sys.executable), script]
                        ],
                    },
                    "status_path": sid + ".json",
                    "expected_progress": target,
                    "request": {
                        "resource_id": "unit",
                        "device_uuids": ["GPU-fixture"],
                        "peak_memory_mb": 4096,
                        "headroom_mb": 1024,
                        "expected_seconds": 900,
                        "buffer_seconds": 60,
                        "priority": 10,
                        "main_table_ref": "Synthetic T1",
                    },
                    "after": after or [],
                }

            def register(value):
                path = root / (value["task_id"] + "-contract.json")
                path.write_text(json.dumps(value))
                manager.register(path)
                p = runtime.project("example")
                if value["run_id"] not in runtime.read(p)["runs"]:
                    ref = {
                        "path": path.name,
                        "sha256": evidence.digest(path.read_bytes()),
                    }
                    local_plan = source / path.name
                    local_plan.write_bytes(path.read_bytes())
                    runtime.prepare(
                        {
                            "project_id": "example",
                            "run_id": value["run_id"],
                            "owner": manager.OWNER,
                            "expected_revision": runtime.read(p)["revision"],
                            "main_table_version": "T1",
                            "authorization_valid_until": value["approval"][
                                "valid_until"
                            ],
                            "sources": {
                                key: ref
                                for key in ("plan", "main_table", "authorization")
                            },
                        }
                    )

            def state(value):
                return manager.read(manager.job_directory(value) / "STATE.json")

            def wait_exit(value):
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    if (manager.job_directory(value) / "LAUNCH_EXIT.json").is_file():
                        return
                    time.sleep(0.05)
                raise AssertionError("Synthetic launcher did not exit")

            assert manager.scan_once()["projects"][0]["state"] == "unknown"
            checks.append(
                "unmanaged project is unknown rather than idle or progressing"
            )
            first = contract("first")
            second = contract("second", [{"task_id": "first", "gate": "completed"}])
            review = contract(
                "review", [{"task_id": "second", "gate": "evidence_accepted"}], target=2
            )
            with manager.ownership():
                register(first)
                try:
                    with manager.ownership():
                        raise AssertionError("Duplicate manager acquired ownership")
                except BlockingIOError:
                    pass
            checks.append("single manager lock permits atomic project registration")
            duplicate = {
                **first,
                "task_id": "duplicate",
                "status_path": "duplicate.json",
            }
            try:
                register(duplicate)
            except ValueError:
                pass
            else:
                raise AssertionError("One-run authorization duplicated across task IDs")
            checks.append(
                "different task IDs cannot repeat the same authorized project/run"
            )
            register(second)
            register(review)
            observe([{"uuid": "GPU-fixture", "pid": 999, "start_ticks": "20"}])
            manager.scan_once()
            assert state(first)["phase"] == "queued"
            observe()
            manager.scan_once()
            assert (
                state(first)["phase"] == "submitted"
                and state(second)["phase"] == "queued"
            )
            checks.append(
                "busy resource defers then automatically admits the same ready task"
            )
            wait_exit(first)
            output_time = (source / "first.json").stat().st_mtime_ns
            repeat = subprocess.run(
                [
                    sys.executable,
                    str(manager.ROOT / "scripts/research_job_runner.py"),
                    str(manager.job_directory(first)),
                ],
                capture_output=True,
                check=False,
            )
            assert (
                repeat.returncode != 0
                and (source / "first.json").stat().st_mtime_ns == output_time
            )
            checks.append(
                "durable runner gate rejects repeated invocation of the same job"
            )
            manager.scan_once()
            assert state(first)["phase"] != "completed"
            checks.append(
                "launcher exit and old absence observation cannot qualify task completion"
            )
            observe()
            manager.scan_once()
            assert (
                state(first)["phase"] == "completed"
                and state(second)["phase"] == "submitted"
            )
            checks.append(
                "verified completion releases GPU and launches successor in the same scheduling cycle"
            )
            wait_exit(second)
            manager.scan_once()
            observe()
            manager.scan_once()
            assert (
                state(second)["phase"] == "completed"
                and state(review)["phase"] == "queued"
            )
            checks.append(
                "scientific-evidence predecessor gate cannot be bypassed by process completion"
            )
            with patch.object(
                evidence,
                "snapshot",
                return_value={
                    "events": [
                        {
                            "project_id": "example",
                            "run_id": "second",
                            "sync_state": "main_ready",
                        }
                    ]
                },
            ):
                observe()
                manager.scan_once()
            assert state(review)["phase"] == "submitted"
            wait_exit(review)
            manager.scan_once()
            observe()
            manager.scan_once()
            assert (
                state(review)["phase"] != "completed"
                and state(review)["reason"] == "output_coverage_incomplete"
            )
            checks.append("partial output never releases claim as complete")
            claim = state(review)["claim_id"]
            assert any(c["claim_id"] == claim for c in gpu.snapshot()["claims"])
            raw_status = manager.task_status(review)
            obs = manager.observations()["unit"]
            obs["processes"] = [
                {"uuid": "GPU-fixture", "pid": 12345, "start_ticks": "200"}
            ]
            assert (
                manager.proof(review, obs, raw_status)["owned_process_present"] is False
            )
            checks.append("PID reuse cannot impersonate the registered GPU process")
            obs["processes"] = [
                {"uuid": "GPU-fixture", "pid": 999, "start_ticks": None}
            ]
            try:
                manager.proof(review, obs, raw_status)
            except ValueError:
                pass
            else:
                raise AssertionError("Unknown PID namespace qualified absence")
            checks.append(
                "unknown GPU process birth identity prevents false absence and release"
            )
            paused = contract("paused")
            register(paused)
            manager.write(
                state_home / "config.json",
                {"enabled": False, "dispatch_enabled": True, "probe_enabled": False},
            )
            disabled = subprocess.run(
                [
                    sys.executable,
                    str(manager.ROOT / "scripts/research_job_runner.py"),
                    str(manager.job_directory(paused)),
                ],
                capture_output=True,
                check=False,
            )
            assert disabled.returncode != 0 and not (source / "paused.json").exists()
            checks.append("global pause is rechecked at the actual launcher handoff")
            manager.write(
                state_home / "config.json",
                {"enabled": "false", "dispatch_enabled": True, "probe_enabled": False},
            )
            try:
                manager.config()
            except ValueError:
                pass
            else:
                raise AssertionError("String false enabled unattended execution")
            checks.append("malformed boolean switches never enable dispatch")
            manager.write(
                state_home / "config.json",
                {"enabled": True, "dispatch_enabled": True, "probe_enabled": False},
            )
            manager.write(platform / "dispatch/project.json", {"mode": "paused"})
            manager.scan_once()
            assert state(paused)["reason"] == "project_not_active"
            checks.append(
                "project pause blocks new execution without killing existing work"
            )
            changed = contract("changed")
            register(changed)
            script.write_text(script.read_text() + "\n# changed fixture\n")
            manager.write(platform / "dispatch/project.json", {"mode": "active"})
            manager.scan_once()
            assert (
                state(changed)["phase"] == "queued"
                and state(changed)["reason"] == "contract_or_authorization_changed"
            )
            checks.append("pinned launcher source change blocks unattended dispatch")
            uncertain = contract("uncertain")
            register(uncertain)
            manager.write(
                manager.job_directory(uncertain) / "STATE.json",
                {"phase": "launch_uncertain"},
            )
            manager.scan_once()
            assert (
                state(uncertain)["phase"] == "launch_uncertain"
                and not (source / "uncertain.json").exists()
            )
            checks.append("unknown handoff survives scans without duplicate launch")
            payload = manager.snapshot()
            assert payload["state"] == "healthy"
            text = json.dumps(payload)
            assert all(
                s not in text
                for s in [
                    str(source),
                    "GPU-fixture",
                    "total_memory_mb",
                    '"launch":',
                    "authorization_ref",
                ]
            )
            checks.append(
                "management API projection omits source commands physical IDs and capacity"
            )
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "remote_calls": 0,
                "model_calls": 0,
                "real_experiments": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
