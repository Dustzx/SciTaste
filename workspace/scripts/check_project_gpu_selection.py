"""Project-side idle GPU selection checks. Synthetic resources, no remote calls."""

import datetime as dt
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import experiment_sync as evidence
import project_runtime as runtime
import resource_coordinator as gpu


def main():
    checks = []
    with (
        tempfile.TemporaryDirectory(prefix="project-gpu-test-") as temp,
        patch.object(gpu, "HOME", Path(temp)),
        patch.object(evidence, "REGISTRY", Path(temp) / "projects.json"),
    ):
        data = {
            "schema_version": 1,
            "resources": [
                {"resource_id": sid, "availability": "long_term"}
                for sid in ["small", "large", "excluded"]
            ],
            "storage_pools": [],
        }
        (gpu.HOME / "registry.json").write_text(json.dumps(data))

        def observe(sid, capacity, occupied=False):
            gpu.observe(
                {
                    "resource_id": sid,
                    "observed_at": dt.datetime.now(dt.UTC).isoformat(),
                    "machine_id": sid,
                    "devices": [
                        {
                            "uuid": sid + "-" + str(i),
                            "total_memory_mb": capacity,
                            "free_memory_mb": capacity,
                            "occupied": occupied,
                        }
                        for i in range(2)
                    ],
                }
            )

        source = Path(temp) / "project"
        platform = source / "platform"
        platform.mkdir(parents=True)
        (source / "PLAN.md").write_text("Synthetic authorized plan")
        evidence.REGISTRY.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "projects": [
                        {
                            "project_id": "example",
                            "source_root": str(source),
                            "integration_dir": str(platform),
                        }
                    ],
                }
            )
        )

        def intent(run, **extra):
            p = runtime.project("example")
            if run not in runtime.read(p)["runs"]:
                ref = {
                    "path": "PLAN.md",
                    "sha256": evidence.digest((source / "PLAN.md").read_bytes()),
                }
                runtime.prepare(
                    {
                        "project_id": "example",
                        "run_id": run,
                        "owner": run,
                        "expected_revision": runtime.read(p)["revision"],
                        "main_table_version": "T1",
                        "authorization_valid_until": (
                            dt.datetime.now(dt.UTC) + dt.timedelta(hours=1)
                        ).isoformat(),
                        "sources": {
                            key: ref for key in ("plan", "main_table", "authorization")
                        },
                    }
                )
            return {
                "project_id": "example",
                "run_id": run,
                "owner": run,
                "allowed_resource_ids": ["small", "large"],
                "device_count": 1,
                "peak_memory_mb": 4096,
                "headroom_mb": 1024,
                "expected_seconds": 900,
                "buffer_seconds": 60,
                "priority": 10,
                "authorization_ref": "Synthetic one-run authorization",
                "main_table_ref": "Synthetic T1",
                **extra,
            }

        waiting = gpu.reserve_idle(intent("unverified"))
        assert waiting["status"] == "waiting_no_verified_fit"
        checks.append("unknown resources do not become empty GPUs")
        observe("small", 8192)
        observe("large", 32768)
        observe("excluded", 6144)
        first = gpu.reserve_idle(intent("one"))
        assert (
            first["resource_id"] == "small"
            and not first["launch_allowed"]
            and first["needs_begin_launch"]
        )
        assert "small-0" not in json.dumps(
            first
        ) and "total_memory_mb" not in json.dumps(first)
        assert Path(first["allocation_file"]).stat().st_mode & 0o777 == 0o600
        checks.append(
            "smallest verified fit wins within explicit allowed pool and private receipt hides detail"
        )
        repeated = gpu.reserve_idle(intent("one"))
        assert (
            repeated["claim_id"] == first["claim_id"] and not repeated["launch_allowed"]
        )
        checks.append(
            "same-run reuse requires reconciliation instead of a second launch"
        )
        bypass = {
            k: v
            for k, v in intent("one").items()
            if k not in {"allowed_resource_ids", "device_count"}
        }
        bypass.update(
            owner="other-window",
            request_id="bypass",
            resource_id="excluded",
            device_uuids=["excluded-0"],
        )
        gpu.enqueue(bypass)
        try:
            gpu.acquire("bypass", "other-window")
        except ValueError:
            pass
        else:
            raise AssertionError("Low-level API bypassed project/run uniqueness")
        gpu.cancel("bypass", "other-window")
        checks.append(
            "low-level admission cannot bypass same project/run protection on a different GPU"
        )
        try:
            gpu.reserve_idle(intent("one", peak_memory_mb=2048))
        except ValueError:
            pass
        else:
            raise AssertionError("Changed demand silently rebound same run")
        checks.append(
            "changed demand cannot silently mutate an existing run allocation"
        )
        intent("two")
        intent("three")
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(
                pool.map(lambda run: gpu.reserve_idle(intent(run)), ["two", "three"])
            )
        assert all(r["status"] == "reserved_not_started" for r in results)
        records = [
            json.loads(Path(r["allocation_file"]).read_text())
            for r in [first, *results]
        ]
        assert len({uuid for r in records for uuid in r["device_uuids"]}) == 3
        checks.append(
            "concurrent project windows select different physical GPUs and fall back to next legal node"
        )
        pair = gpu.reserve_idle(intent("pair", device_count=2))
        assert pair["status"] == "waiting_no_verified_fit"
        checks.append(
            "multi-GPU job never silently spans nodes or returns a partial allocation"
        )
        with patch(
            "gpu_probe.probe", side_effect=ValueError("fixture authentication failure")
        ):
            failed_refresh = gpu.reserve_idle(intent("refresh"), refresh=True)
        assert failed_refresh["status"] == "waiting_no_verified_fit"
        checks.append("failed live refresh cannot fall back to cached idle capacity")
        with patch.object(gpu, "fresh", side_effect=ValueError("stale fixture")):
            stale = gpu.reserve_idle(intent("stale"))
        assert stale["status"] == "waiting_no_verified_fit"
        checks.append("stale observations cannot support project-side admission")
        assert all(c["state"] == "reserved" for c in gpu.snapshot()["claims"])
        checks.append(
            "selection reserves resources without launching or relabelling any experiment running"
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
