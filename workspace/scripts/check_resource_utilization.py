"""Synthetic utilization diagnostics and optional sensor metrics. No SSH or GPUs."""

import contextlib
import copy
import datetime as dt
import io
import json
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import experiment_sync
import gpu_probe
import resource_coordinator as gpu
import resource_utilization as usage


def main():
    now = dt.datetime.now(dt.UTC).timestamp()
    checks = []

    def stamp(offset=0):
        return dt.datetime.fromtimestamp(now + offset, dt.UTC).isoformat()

    obs = {
        "resource_id": "unit",
        "observed_at": stamp(),
        "machine_id": "synthetic-machine",
        "boot_id": "synthetic-boot",
        "_resource_sha256": "source",
        "devices": [
            {
                "uuid": "GPU-synthetic",
                "total_memory_mb": 100000,
                "free_memory_mb": 83000,
                "occupied": True,
                "gpu_utilization_percent": 0,
            }
        ],
        "processes": [
            {
                "uuid": "GPU-synthetic",
                "pid": 42,
                "start_ticks": "123",
                "used_memory_mb": 17000,
            }
        ],
    }
    claims = [
        {
            "claim_id": "claim",
            "project_id": "example",
            "device_uuids": ["GPU-synthetic"],
            "peak_memory_mb": 74000,
            "headroom_mb": 8000,
            "reserved_at": now - 1800,
            "state": "running",
        }
    ]

    def result(sample=obs, active=claims, history=()):
        return usage.diagnose(sample, active, history, now=now)["devices"][0]

    assert (
        result()["state"] == "budget_review_candidate"
        and result()["allocation_change_allowed"] is False
    )
    checks.append(
        "one low-memory sample is only a budget-review candidate, never an allocation decision"
    )
    history = [{**copy.deepcopy(obs), "observed_at": stamp(delta)} for delta in [-900, -300]]
    assert result(history=history)["state"] == "budget_review_sustained"
    assert result(history=[history[0]])["state"] == "budget_review_candidate"
    checks.append(
        "sustained hint needs multiple observations spanning the declared minimum interval"
    )
    other_boot = [{**s, "boot_id": "previous-boot"} for s in history]
    other_source = [{**s, "_resource_sha256": "old-source"} for s in history]
    assert (
        result(history=other_boot)["state"]
        == result(history=other_source)["state"]
        == "budget_review_candidate"
    )
    checks.append("different boot or source binding never establishes persistence")
    no_boot = {**copy.deepcopy(obs), "boot_id": None}
    assert (
        result(no_boot, history=[{**s, "boot_id": None} for s in history])["state"]
        == "budget_review_candidate"
    )
    conflict = copy.deepcopy(history[0])
    conflict["devices"][0]["gpu_utilization_percent"] = 99
    assert result(history=[conflict, *history])["state"] == "budget_review_candidate"
    checks.append(
        'missing boot identity and duplicate-time contradictory telemetry '
        'cannot establish persistent underuse'
    )
    busy = copy.deepcopy(obs)
    busy["devices"][0]["gpu_utilization_percent"] = 99
    assert result(busy)["state"] == "compute_bound"
    checks.append(
        "high compute blocks the inference that free VRAM implies useful extra concurrency"
    )
    small = [{**claims[0], "peak_memory_mb": 20000, "headroom_mb": 5000}]
    assert result(active=small)["state"] == "exclusive_capacity_review"
    assert result(active=small)["allocation_change_allowed"] is False
    assert result(busy, active=small)["state"] == "compute_bound"
    shared = [{**small[0], "sharing_mode": "memory_budgeted"}]
    assert result(active=shared)["state"] == "observed"
    assert result({**obs, "observed_at": stamp(-300)}, active=small)["state"] == "unknown"
    checks.append(
        'small accurate budgets still flag whole-card exclusivity; '
        'shared, compute-bound and stale cases stay distinct'
    )
    assert result(active=[])["state"] == "unclaimed_process"
    missing = copy.deepcopy(obs)
    missing["processes"] = []
    missing["devices"][0]["occupied"] = False
    assert result(missing)["state"] == "process_missing"
    checks.append(
        'unclaimed processes and reservations without processes are '
        'review states, never silently free'
    )
    stale = {**obs, "observed_at": stamp(-300)}
    assert result(stale)["state"] == "unknown" and result(stale)["used_memory_mb"] is None
    checks.append("stale sensors withdraw current utilization qualification")
    exceeded = copy.deepcopy(obs)
    exceeded["devices"][0]["free_memory_mb"] = 10000
    assert result(exceeded)["state"] == "usage_exceeds_reserved"
    checks.append(
        "actual usage beyond aggregate reservations is surfaced without blaming a specific process"
    )
    no_metric = copy.deepcopy(obs)
    no_metric["devices"][0].pop("gpu_utilization_percent")
    assert (
        result(no_metric, history=[{**s, "devices": no_metric["devices"]} for s in history])[
            "state"
        ]
        == "budget_review_candidate"
    )
    checks.append("missing compute telemetry is unknown rather than zero or sustained underuse")
    report = usage.diagnose(obs, claims, history, now=now)
    public = json.dumps(usage.projection(report))
    assert not any(
        value in public
        for value in [
            "GPU-synthetic",
            "synthetic-machine",
            "74000",
            "17000",
            "example",
            "claim_ids",
            "total_memory_mb",
        ]
    )
    checks.append(
        'browser projection has qualitative hints without capacity, '
        'ratios, physical identities or project records'
    )
    with (
        tempfile.TemporaryDirectory() as temp,
        patch.object(gpu, "HOME", Path(temp)),
        patch.object(experiment_sync, "REGISTRY", Path(temp) / "absent-projects.json"),
    ):
        assert usage.snapshot() == {} and not list(Path(temp).iterdir())
        (gpu.HOME / "registry.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "resources": [{"resource_id": "unit", "availability": "long_term"}],
                }
            )
        )
        local = copy.deepcopy(obs)
        local.pop("_resource_sha256")
        gpu.observe(local)
        with gpu.transaction(readonly=True) as db:
            before = list(db.execute("SELECT * FROM history"))
        assert usage.snapshot()["unit"]["findings"] == ["unclaimed_process"]
        assert "efficiency" in gpu.snapshot()["resources"][0]
        with gpu.transaction(readonly=True) as db:
            assert list(db.execute("SELECT * FROM history")) == before
        checks.append(
            'fresh clone remains empty; reading diagnostics and API cannot '
            'mutate reservations or observation history'
        )

    class SensorPath:
        def __init__(self, value):
            self.value = str(value)

        @property
        def name(self):
            return self.value.rsplit("/", 1)[-1]

        def __truediv__(self, child):
            return SensorPath(self.value + "/" + child)

        def iterdir(self):
            return iter([SensorPath("/proc/142")])

        def is_file(self):
            return True

        def read_text(self):
            if self.value.endswith("/sched"):
                return "worker (42, #threads: 1)"
            if self.value.endswith("/stat"):
                return "42 (worker) " + " ".join(["S"] + ["0"] * 18 + ["123"])
            return "synthetic-identity"

    def sensor(cmd, **kwargs):
        columns = next(x for x in cmd if x.startswith("--query-"))
        output = {
            "--query-gpu=uuid,memory.total,memory.free": "GPU-synthetic, 100000, 83000\n",
            "--query-compute-apps=gpu_uuid,pid": "GPU-synthetic, 42\n",
            "--query-gpu=uuid,utilization.gpu": "GPU-synthetic, 99\n",
            "--query-compute-apps=gpu_uuid,pid,used_gpu_memory": "GPU-synthetic, 42, 17000\n",
        }
        return SimpleNamespace(stdout=output[columns])

    def capture(handler):
        stream = io.StringIO()
        with (
            patch("pathlib.Path", SensorPath),
            patch("subprocess.run", side_effect=handler),
            contextlib.redirect_stdout(stream),
        ):
            exec(compile(gpu_probe.REMOTE, "synthetic-sensor", "exec"), {})  # noqa: S102 - Repository-owned sensor; OS access is mocked.
        return json.loads(stream.getvalue())

    sample = capture(sensor)
    assert (
        sample["devices"][0]["gpu_utilization_percent"] == 99
        and sample["processes"][0]["used_memory_mb"] == 17000
        and sample["processes"][0]["pid"] == 42
        and sample["processes"][0]["namespace_pid"] == 142
        and sample["processes"][0]["start_ticks"] == 123
    )

    def unsupported(cmd, **kwargs):
        if any("utilization.gpu" in c or "used_gpu_memory" in c for c in cmd):
            raise subprocess.CalledProcessError(1, cmd)
        return sensor(cmd, **kwargs)

    sample = capture(unsupported)
    assert (
        sample["devices"][0]["gpu_utilization_percent"] is None
        and sample["processes"][0]["used_memory_mb"] is None
    )
    assert sample["devices"][0]["occupied"] is True
    checks.append(
        'sensor records compute and per-process memory, and unsupported '
        'metrics never hide occupied processes'
    )
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "remote_calls": 0,
                "model_calls": 0,
                "allocation_changes": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
