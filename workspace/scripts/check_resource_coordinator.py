"""Synthetic multi-window admission checks; no GPU, SSH or research workload."""

import datetime as dt
import json
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import resource_coordinator as rc


def stamp(offset=0):
    return dt.datetime.fromtimestamp(time.time() + offset, dt.UTC).isoformat()


def main():
    checks = []

    def rejected(fn, label):
        try:
            fn()
        except (ValueError, KeyError, StopIteration):
            checks.append(label)
        else:
            raise AssertionError(label)

    with (
        tempfile.TemporaryDirectory(prefix="resource-coordinator-test-") as temp,
        patch.object(rc, "HOME", Path(temp)),
    ):
        path = rc.HOME / "registry.json"
        data = {
            "schema_version": 1,
            "resources": [
                {
                    "resource_id": sid,
                    "label": sid,
                    "availability": "long_term",
                    "connection": {"host": "synthetic.invalid"},
                }
                for sid in ("entry-one", "entry-two")
            ],
            "storage_pools": [{"pool_id": "shared"}],
        }
        path.write_text(json.dumps(data))
        assert rc.snapshot()["claims"] == [] and all(
            r["state"] == "unverified" for r in rc.snapshot()["resources"]
        )
        checks.append("registration alone never qualifies a GPU as available")

        def observation(
            sid="entry-one", occupied=False, offset=0, machine="synthetic-host"
        ):
            return {
                "resource_id": sid,
                "observed_at": stamp(offset),
                "machine_id": machine,
                "devices": [
                    {
                        "uuid": "GPU-example",
                        "total_memory_mb": 16384,
                        "free_memory_mb": 12288,
                        "occupied": occupied,
                    }
                ],
            }

        def request(sid, rid, priority=10, **extra):
            return {
                "request_id": rid,
                "resource_id": sid,
                "owner": rid,
                "project_id": "example-project",
                "run_id": rid,
                "authorization_ref": "Synthetic authorization only",
                "main_table_ref": "T1 fixture",
                "device_uuids": ["GPU-example"],
                "peak_memory_mb": 8192,
                "headroom_mb": 2048,
                "expected_seconds": 900,
                "buffer_seconds": 60,
                "priority": priority,
                **extra,
            }

        req = request("entry-one", "one")
        rc.enqueue(req)
        rejected(
            lambda: rc.acquire("one", "one"),
            "unobserved resource cannot be reserved",
        )
        rejected(
            lambda: rc.observe(observation(offset=-300)),
            "old observations cannot be relabelled fresh",
        )
        rc.observe(observation())
        rc.observe(observation("entry-two"))
        rejected(
            lambda: rc.observe(observation("entry-two", machine="other-host")),
            "contradictory UUID to host identity is rejected",
        )
        rc.observe(observation("entry-one", occupied=True))
        rc.enqueue(request("entry-two", "two"))
        rejected(
            lambda: rc.acquire("two", "two"),
            "latest occupied observation protects all aliases",
        )
        idle = observation("entry-one")
        rc.observe(idle)
        rc.observe(
            {
                **observation("entry-two", occupied=True),
                "observed_at": idle["observed_at"],
            }
        )
        rejected(
            lambda: rc.acquire("two", "two"),
            "equal-time conflicting observations are merged conservatively",
        )
        rc.observe(observation())
        rc.enqueue(request("entry-one", "urgent", priority=0))
        rejected(
            lambda: rc.acquire("two", "two"),
            "higher priority waits protect the same physical card across aliases",
        )
        rc.cancel("urgent", "urgent")
        rc.cancel("one", "one")
        data["resources"][1]["connection"]["host"] = "changed.invalid"
        path.write_text(json.dumps(data))
        rejected(
            lambda: rc.acquire("two", "two"),
            "changed registration invalidates old observation",
        )
        rc.observe(observation("entry-two"))
        rc.enqueue(request("entry-one", "three"))

        def acquire(rid):
            try:
                return rc.acquire(rid, rid)["claim_id"]
            except ValueError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            winners = list(pool.map(acquire, ["two", "three"]))
        winner = next(rid for rid in winners if rid)
        assert sum(rid is not None for rid in winners) == 1
        checks.append("concurrent aliases produce exactly one atomic reservation")
        assert rc.snapshot()["claims"][0]["state"] == "reserved"
        checks.append("reservation is never labelled running before process evidence")
        proof = {
            "observed_at": stamp(),
            "observer": "synthetic check",
            "run_id": winner,
            "machine_id": "synthetic-host",
            "device_uuids": ["GPU-example"],
            "owned_process_absent": True,
        }
        running = {**proof, "observed_at": stamp(), "owned_process_present": True}
        rc.finish(winner, winner, running, running=True)
        rejected(
            lambda: rc.finish(winner, winner, proof),
            "pre-launch absence proof cannot release a later observed running job",
        )
        proof["observed_at"] = stamp()
        rejected(
            lambda: rc.finish(winner, "wrong-window", proof),
            "another window cannot release the claim",
        )
        with (
            patch.object(rc.time, "time", return_value=time.time() + 2000),
            patch.object(rc, "FRESH_SECONDS", 5000),
        ):
            assert any(r["state"] == "overdue" for r in rc.snapshot()["resources"])
            loser = "three" if winner == "two" else "two"
            rejected(
                lambda: rc.acquire(loser, loser),
                "expired reservations remain locked until process exit inspection",
            )
        proof["observed_at"] = stamp()
        rc.finish(winner, winner, proof)
        assert rc.snapshot()["claims"] == []
        checks.append(
            "verified owner release clears occupancy without deleting history"
        )
        rc.cancel(loser, loser)
        rc.observe(observation())
        bad = request("entry-one", "memory", peak_memory_mb=15000)
        rc.enqueue(bad)
        rejected(
            lambda: rc.acquire("memory", "memory"),
            "peak memory plus headroom must fit",
        )
        rc.cancel("memory", "memory")
        rc.enqueue(
            request("entry-one", "multi", device_uuids=["GPU-example", "GPU-missing"])
        )
        rejected(
            lambda: rc.acquire("multi", "multi"),
            "multi-device reservation is all-or-nothing",
        )
        assert rc.snapshot()["claims"] == []
        rc.cancel("multi", "multi")
        data["resources"][0].update(availability="until", available_until=stamp(30))
        path.write_text(json.dumps(data))
        rc.observe(observation())
        rc.enqueue(request("entry-one", "deadline"))
        rejected(
            lambda: rc.acquire("deadline", "deadline"),
            "estimated work and buffer must fit the availability window",
        )
        payload = rc.encoded(rc.snapshot())
        assert all(
            secret not in payload
            for secret in [
                "synthetic.invalid",
                "changed.invalid",
                "GPU-example",
                "synthetic-host",
                "total_memory_mb",
                "free_memory_mb",
                "authorization_ref",
            ]
        )
        checks.append(
            "web projection omits endpoints capacities physical IDs and private source references"
        )
        assert rc.snapshot()["storage_pool_count"] == 1
        checks.append("shared storage is registered once rather than per node")
        empty = rc.HOME / "empty-clone"
        with patch.object(rc, "HOME", empty):
            assert rc.snapshot()["resources"] == [] and not empty.exists()
        checks.append("fresh clone reads empty state without creating private data")
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "model_calls": 0,
                "remote_calls": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
