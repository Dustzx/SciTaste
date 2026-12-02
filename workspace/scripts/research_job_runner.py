"""Durable launcher receipts. Launcher exit alone is never scientific completion."""

import argparse
import datetime as dt
import fcntl
import json
import os
import subprocess
from pathlib import Path

import experiment_sync
import research_supervisor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    args = parser.parse_args()
    job = args.job.resolve()
    descriptor = os.open(
        job / "runner.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600
    )
    with os.fdopen(descriptor, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (job / "LAUNCH_STARTED.json").exists():
            raise ValueError(
                "Launcher receipt already exists; never repeat an unknown launch"
            )
        run_job(job)


def run_job(job):
    contract = json.loads((job / "CONTRACT.json").read_text())
    research_supervisor.validate(contract)
    settings = (
        Path(research_supervisor.project(contract["project_id"])["integration_dir"])
        / "dispatch/project.json"
    )
    if (
        not research_supervisor.config().get("enabled")
        or not research_supervisor.config().get("dispatch_enabled")
        or research_supervisor.read(settings).get("mode") != "active"
    ):
        raise ValueError("Dispatch was disabled before process creation")
    state = research_supervisor.read(job / "STATE.json")
    if state.get("phase") not in {"launch_uncertain", "submitted"} or not state.get(
        "claim_id"
    ):
        raise ValueError("Manager handoff and acquired GPU claim required")
    with research_supervisor.gpu.transaction(readonly=True) as db:
        row = db.execute(
            "SELECT record,state FROM claims WHERE id=?", (state["claim_id"],)
        ).fetchone()
    if not row or row[1] != "reserved":
        raise ValueError("No reserved GPU claim at launch")
    claim = json.loads(row[0])
    if (
        claim["owner"] != research_supervisor.OWNER
        or claim["project_id"] != contract["project_id"]
        or claim["run_id"] != contract["run_id"]
        or claim["resource_id"] != contract["request"]["resource_id"]
        or set(claim["device_uuids"]) != set(contract["request"]["device_uuids"])
    ):
        raise ValueError("Launcher does not own the exact reserved devices")
    import project_runtime

    p = project_runtime.project(contract["project_id"])
    current = project_runtime.read(p)
    run = project_runtime.run_for(
        current, contract["run_id"], research_supervisor.OWNER
    )
    if (
        current["control"] != "active"
        or run["phase"] != "launch_uncertain"
        or run["claim_id"] != state["claim_id"]
        or not run["launch_recorded_at"]
    ):
        raise ValueError("Canonical project launch state no longer permits handoff")
    for ref in run["sources"].values():
        project_runtime.pin(p, ref)
    project_runtime.inspect_launch(claim)
    launch = contract["launch"]
    started = {"at": dt.datetime.now(dt.UTC).isoformat(), "run_id": contract["run_id"]}
    experiment_sync.atomic_write(
        job / "LAUNCH_STARTED.json", json.dumps(started).encode()
    )
    code = None
    try:
        with (job / "launcher.log").open("ab") as log:
            code = subprocess.run(
                launch["argv"], cwd=launch["cwd"], stdout=log, stderr=log, check=False
            ).returncode
    finally:
        experiment_sync.atomic_write(
            job / "LAUNCH_EXIT.json",
            json.dumps(
                {
                    **started,
                    "ended_at": dt.datetime.now(dt.UTC).isoformat(),
                    "exit_code": code,
                }
            ).encode(),
        )


if __name__ == "__main__":
    main()
