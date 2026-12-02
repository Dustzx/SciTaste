"""Synthetic remaining-VRAM admission, identity credit and scope preservation.

All observations and authorizations are fixtures in a temporary workspace.
No real project state, GPU, SSH, process or resource reservation is touched.
"""

import contextlib
import copy
import datetime as dt
import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import project_runtime as runtime
import resource_coordinator as gpu


def main():
    checks = []

    def stamp():
        return dt.datetime.now(dt.UTC).isoformat()

    with tempfile.TemporaryDirectory(prefix="shared-capacity-check-") as temp:
        root = Path(temp)
        source = root / "project"
        source.mkdir()
        authority = source / "SHARING.json"
        authority.write_text(
            json.dumps(
                {
                    "project_id": "example",
                    "owner": "window",
                    "allowed_resource_ids": ["pool"],
                    "user_instruction": "Allow bounded sharing for these synthetic tasks.",
                    "allow_colocation_with_existing_budgeted_claims": True,
                    "same_project_owner_only": True,
                    "allow_verified_own_resident_credit": True,
                }
            )
        )
        reference = {
            "path": authority.name,
            "sha256": hashlib.sha256(authority.read_bytes()).hexdigest(),
        }
        with (
            patch.object(gpu, "HOME", root / "resources"),
            patch.object(runtime, "project", return_value={"source_root": str(source)}),
            patch.object(runtime, "admission", side_effect=lambda _: contextlib.nullcontext()),
            patch.object(runtime, "preflight"),
        ):
            gpu.HOME.mkdir()
            (gpu.HOME / "registry.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "resources": [{"resource_id": "pool", "availability": "long_term"}],
                    }
                )
            )

            def observation(used=0, occupied=False):
                return {
                    "resource_id": "pool",
                    "observed_at": stamp(),
                    "machine_id": "machine",
                    "boot_id": "boot",
                    "devices": [
                        {
                            "uuid": "GPU-example",
                            "total_memory_mb": 100000,
                            "free_memory_mb": 100000 - used,
                            "occupied": occupied,
                        }
                    ],
                    "processes": [
                        {
                            "uuid": "GPU-example",
                            "pid": 900,
                            "namespace_pid": 20,
                            "start_ticks": 123,
                            "used_memory_mb": used,
                        }
                    ]
                    if occupied
                    else [],
                }

            gpu.observe(observation())
            old = {
                "request_id": "previous",
                "resource_id": "pool",
                "project_id": "example",
                "run_id": "family-old",
                "owner": "window",
                "authorization_ref": "Fixture plan",
                "main_table_ref": "T1",
                "device_uuids": ["GPU-example"],
                "peak_memory_mb": 50000,
                "headroom_mb": 10000,
                "expected_seconds": 1000,
                "buffer_seconds": 100,
                "priority": 10,
            }
            old.update(sharing_mode="memory_budgeted", sharing_authorization=reference)
            gpu.enqueue(old)
            gpu.acquire("previous", "window")
            proof = {
                "observed_at": stamp(),
                "observer": "fixture",
                "run_id": "family-old",
                "machine_id": "machine",
                "boot_id": "boot",
                "device_uuids": ["GPU-example"],
                "owned_process_present": True,
                "execution_processes": [{"pid": 20, "start_ticks": 123, "gpu_uuid": "GPU-example"}],
            }
            gpu.finish("previous", "window", proof, running=True)
            sample = observation(30000, True)
            gpu.observe(sample)
            intent = {
                k: v
                for k, v in old.items()
                if k not in {"request_id", "resource_id", "device_uuids"}
            }
            intent.update(
                run_id="family-new",
                allowed_resource_ids=["pool"],
                device_count=1,
                peak_memory_mb=35000,
                headroom_mb=5000,
                sharing_mode="memory_budgeted",
                sharing_authorization=reference,
                colocation_scope="same_project_owner",
                colocation_peer_run_prefix="family-",
                credit_own_resident_memory=True,
            )
            conservative = gpu.reserve_idle(
                {**intent, "run_id": "family-no-credit", "credit_own_resident_memory": False}
            )
            assert conservative["status"] == "waiting_no_verified_fit"
            checks.append(
                "without verified resident credit, conservative full-budget protection remains"
            )
            with gpu.transaction(readonly=True) as db:
                previous = db.execute("SELECT record FROM claims WHERE id='previous'").fetchone()[0]
            result = gpu.reserve_idle(intent)
            assert result["status"] == "reserved_not_started" and not result["launch_allowed"]
            allocation = json.loads(Path(result["allocation_file"]).read_text())
            assert allocation["colocation_scope"] == "same_project_owner"
            assert allocation["colocation_peer_run_prefix"] == "family-"
            assert allocation["credit_own_resident_memory"] is True
            assert allocation["colocated_claim_ids"] == ["previous"]
            runtime.inspect_launch(allocation)
            checks.append(
                'remaining VRAM fits with full peaks intact; selector preserves '
                'scope through launch recheck'
            )
            repeated = gpu.reserve_idle(intent)
            assert repeated["claim_id"] == result["claim_id"] and not repeated["launch_allowed"]
            checks.append("repeating shared allocation never grants a duplicate launch")
            excess = gpu.reserve_idle({**intent, "run_id": "family-extra"})
            assert excess["status"] == "waiting_no_verified_fit"
            checks.append(
                'already reserved future peaks block a third task even when its '
                'process has not started'
            )
            with gpu.transaction(readonly=True) as db:
                assert (
                    db.execute("SELECT record FROM claims WHERE id='previous'").fetchone()[0]
                    == previous
                )
            checks.append("credit does not modify the old claim, owner, peak or margin")
            scoped = copy.deepcopy(allocation)
            scoped["colocation_peer_run_prefix"] = "different-family-"
            try:
                runtime.inspect_launch(scoped)
            except ValueError:
                checks.append("launch recheck retains run-family isolation")
            else:
                raise AssertionError("run-family restriction was lost")

            foreign = json.loads(previous)
            foreign["project_id"] = "other"
            device = gpu.device_observation(sample["devices"][0], sample)
            assert gpu.resident_credit(device, intent, [foreign]) == 0
            assert not gpu.device_fits(device, intent, [foreign], True)
            checks.append(
                "other projects cannot borrow own-resident credit or enter a same-owner scope"
            )
    print(
        json.dumps(
            {
                "passed_checks": len(checks),
                "checks": checks,
                "remote_calls": 0,
                "model_calls": 0,
                "live_allocation_changes": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
