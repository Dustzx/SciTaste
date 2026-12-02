"""Persistent project/GPU supervisor for explicit immutable one-run contracts."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

import experiment_sync as evidence
import gpu_probe
import resource_coordinator as gpu

ROOT = Path(__file__).resolve().parents[1]
STATE_HOME = Path(
    os.environ.get("SCITASTE_SUPERVISOR_HOME", ROOT / "private/supervisor")
)
OWNER = "research-supervisor"


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    evidence.atomic_write(path, gpu.encoded(value).encode())


def read(path):
    return gpu.load(path)


def config():
    path = STATE_HOME / "config.json"
    value = read(path) if path.is_file() else {}
    for key in ("enabled", "dispatch_enabled", "probe_enabled"):
        if type(value.get(key, False)) is not bool:
            raise ValueError("Supervisor switches require actual booleans")
    return value


@contextmanager
def ownership(name="manager"):
    STATE_HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(STATE_HOME, 0o700)
    descriptor = os.open(
        STATE_HOME / (name + ".lock"), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600
    )
    with os.fdopen(descriptor, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def project(sid):
    return next(p for p in evidence.projects() if p["project_id"] == sid)


def inside(p, name):
    root = Path(p["source_root"]).resolve()
    path = (root / name).resolve()
    if root not in path.parents or path.suffix != ".json":
        raise ValueError("Task state must be a project-local JSON summary")
    return path


def pinned(contract):
    files = contract["launch"]["files"]
    if not isinstance(files, list) or not 1 <= len(files) <= 32:
        raise ValueError("Explicit executable/source bindings required")
    for item in files:
        path = Path(item["path"])
        if (
            not path.is_absolute()
            or not path.is_file()
            or path.stat().st_size > 64 * 1024 * 1024
        ):
            raise ValueError("Bound launcher file unavailable")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Bound launcher changed")
    argv = contract["launch"]["argv"]
    if (
        not isinstance(argv, list)
        or not 1 <= len(argv) <= 128
        or any(not isinstance(s, str) or not s or len(s) > 4000 for s in argv)
    ):
        raise ValueError("Explicit argv required")
    if str(Path(argv[0]).resolve()) not in {
        str(Path(f["path"]).resolve()) for f in files
    }:
        raise ValueError("Executable must be pinned")


def validate(contract):
    gpu.object_value(contract)
    if contract.get("schema_version") != 1:
        raise ValueError("Unsupported task contract")
    for key in ("project_id", "task_id", "run_id"):
        gpu.identity(contract.get(key))
    p = project(contract["project_id"])
    approval = gpu.object_value(contract.get("approval"))
    if (
        approval.get("status") != "approved"
        or approval.get("scope") != "one_run"
        or not approval.get("reference")
    ):
        raise ValueError("Explicit bounded experimental authorization required")
    if gpu.timestamp(approval["valid_until"]) <= time.time():
        raise ValueError("Task authorization expired")
    launch = gpu.object_value(contract.get("launch"))
    if Path(launch["cwd"]).resolve() != Path(p["source_root"]).resolve():
        raise ValueError("Launcher cwd must be registered project root")
    pinned(contract)
    inside(p, contract["status_path"])
    request = gpu.object_value(contract.get("request"))
    for key in ("resource_id",):
        gpu.identity(request.get(key))
    devices = request.get("device_uuids")
    if (
        not isinstance(devices, list)
        or not devices
        or len(devices) != len(set(devices))
    ):
        raise ValueError("Explicit physical device selection required")
    for uuid in devices:
        gpu.identity(uuid)
    for key in ("peak_memory_mb", "expected_seconds", "buffer_seconds"):
        gpu.integer(request.get(key))
    gpu.integer(request.get("headroom_mb"), 0)
    gpu.integer(request.get("priority"), 0, 100)
    if (
        not isinstance(request.get("main_table_ref"), str)
        or not request["main_table_ref"]
    ):
        raise ValueError("Scientific work binding required")
    after = contract.get("after", [])
    if not isinstance(after, list) or len(after) > 32:
        raise ValueError("Invalid dependency list")
    for dependency in after:
        gpu.identity(dependency["task_id"])
        if dependency.get("gate") not in {"completed", "evidence_accepted"}:
            raise ValueError("Explicit predecessor gate required")
    gpu.integer(contract.get("stall_seconds", 1800), 60)
    gpu.integer(contract.get("expected_progress"))
    return p


def job_directory(contract):
    return (
        STATE_HOME
        / "jobs"
        / gpu.fingerprint([contract["project_id"], contract["task_id"]])[:32]
    )


def register(path):
    contract = read(path)
    validate(contract)
    with ownership("register"):
        if any(
            c["project_id"] == contract["project_id"]
            and c["run_id"] == contract["run_id"]
            and c["task_id"] != contract["task_id"]
            for _, c, _ in jobs()
        ):
            raise ValueError("One project/run cannot have multiple execution contracts")
        job = job_directory(contract)
        if (job / "CONTRACT.json").exists():
            if read(job / "CONTRACT.json") != contract:
                raise ValueError("Task identity immutable; register a new bounded task")
        else:
            write(job / "STATE.json", {"phase": "queued", "registered_at": time.time()})
            write(
                job / "CONTRACT.json", contract
            )  # Publish only after initial state is durable.
    return {"status": "registered_not_started", "task_id": contract["task_id"]}


def task_status(contract):
    status = read(inside(project(contract["project_id"]), contract["status_path"]))
    if status.get("run_id") != contract["run_id"]:
        raise ValueError("Run identity mismatch")
    if status.get("status") not in {"running", "completed", "failed", "cancelled"}:
        raise ValueError("Unknown execution status")
    gpu.integer(status.get("progress"), 0)
    return status


def observations():
    result = {}
    if not (gpu.HOME / "coordination.sqlite").is_file():
        return result
    with gpu.transaction(readonly=True) as db:
        for sid, body in db.execute("SELECT resource,record FROM observations"):
            result[sid] = json.loads(body)
    return result


def proof(contract, observation, status):
    gpu.fresh(observation["observed_at"])
    entry = gpu.resource(gpu.registry(), contract["request"]["resource_id"])
    if observation.get("_resource_sha256") != gpu.fingerprint(entry):
        raise ValueError("Resource observation binding changed")
    expected = status.get("gpu_processes")
    if not isinstance(expected, list) or not expected:
        raise ValueError("Owned GPU process identities are not recorded")
    wanted = set(contract["request"]["device_uuids"])
    if not wanted.issubset({d["uuid"] for d in observation["devices"]}):
        raise ValueError("Device visibility changed")
    actual = observation.get("processes")
    if (
        not isinstance(actual, list)
        or not observation.get("boot_id")
        or not status.get("boot_id")
    ):
        raise ValueError("Live process/boot evidence missing")
    if any(a.get("uuid") in wanted and not a.get("start_ticks") for a in actual):
        raise ValueError("GPU occupation exists but process birth identity is unknown")
    for item in expected:
        gpu.integer(item.get("pid"))
        if (
            not isinstance(item.get("start_ticks"), str)
            or not item["start_ticks"].isdigit()
        ):
            raise ValueError("Stable PID birth identity required")
    present = observation["boot_id"] == status["boot_id"] and any(
        a["pid"] == b["pid"]
        and a["start_ticks"] == b["start_ticks"]
        and a["uuid"] in wanted
        for a in actual
        for b in expected
    )
    return {
        "observed_at": observation["observed_at"],
        "observer": OWNER,
        "run_id": contract["run_id"],
        "machine_id": observation["machine_id"],
        "device_uuids": sorted(wanted),
        "owned_process_present": present,
        "owned_process_absent": not present,
    }


def jobs():
    paths = sorted((STATE_HOME / "jobs").glob("*/CONTRACT.json"))
    if len(paths) > 1000:
        raise ValueError("Job capacity exceeded")
    return [
        (path.parent, read(path), read(path.parent / "STATE.json")) for path in paths
    ]


def request_for(contract):
    sid = "mgr-" + gpu.fingerprint([contract["project_id"], contract["task_id"]])[:24]
    return {
        **contract["request"],
        "request_id": sid,
        "owner": OWNER,
        "project_id": contract["project_id"],
        "run_id": contract["run_id"],
        "authorization_ref": contract["approval"]["reference"],
    }


def dependencies_ready(contract, all_jobs, receipts):
    for dep in contract.get("after", []):
        row = next(
            (
                row
                for row in all_jobs
                if row[1]["project_id"] == contract["project_id"]
                and row[1]["task_id"] == dep["task_id"]
            ),
            None,
        )
        if row is None or row[2]["phase"] != "completed":
            return False
        if dep["gate"] == "evidence_accepted" and not any(
            e["project_id"] == contract["project_id"]
            and e["run_id"] == row[1]["run_id"]
            and e["sync_state"] in {"main_ready", "clue_ready"}
            for e in receipts
        ):
            return False
    return True


def launch(job, contract, state, cfg):
    if not cfg.get("dispatch_enabled"):
        state.update(reason="dispatch_disabled")
        return
    validate(contract)
    settings = (
        Path(project(contract["project_id"])["integration_dir"])
        / "dispatch/project.json"
    )
    if not settings.is_file() or read(settings).get("mode") != "active":
        state.update(reason="project_not_active")
        return
    # Existing state cannot serve as evidence for a newly launched run.
    if inside(project(contract["project_id"]), contract["status_path"]).exists():
        state.update(reason="status_preexists_requires_reconciliation")
        return
    req = request_for(contract)
    gpu.enqueue(req)
    try:
        gpu.acquire(req["request_id"], OWNER)
    except (ValueError, KeyError, StopIteration):
        gpu.cancel(req["request_id"], OWNER)
        state.update(reason="waiting_gpu")
        return
    state.update(
        phase="launch_uncertain",
        claim_id=req["request_id"],
        allocated_at=time.time(),
        reason="launcher_handoff",
    )
    write(
        job / "STATE.json", state
    )  # Crash here never becomes an automatic duplicate launch.
    import project_runtime

    try:
        p = project_runtime.project(contract["project_id"])
        project_runtime.mutate(
            {
                "project_id": contract["project_id"],
                "run_id": contract["run_id"],
                "owner": OWNER,
                "expected_revision": project_runtime.read(p)["revision"],
            },
            "begin-launch",
        )
    except (OSError, ValueError, TypeError, KeyError):
        state.update(reason="project_launch_requires_reconciliation")
        return
    with (job / "runner.log").open("ab") as log:
        process = subprocess.Popen(
            [sys.executable, str(ROOT / "scripts/research_job_runner.py"), str(job)],
            cwd=ROOT,
            stdout=log,
            stderr=log,
            start_new_session=True,
        )
    state.update(
        phase="submitted",
        runner_pid=process.pid,
        submitted_at=time.time(),
        reason="awaiting_real_output",
    )


def reconcile(job, contract, state, obs):
    resource_id = contract["request"]["resource_id"]
    if resource_id not in obs:
        state.update(reason="gpu_unverified")
        return
    status = task_status(contract)
    inspected = proof(contract, obs[resource_id], status)
    counter = status["progress"]
    previous = state.get("progress")
    if previous is not None and counter < previous:
        raise ValueError("Progress counter regressed")
    if previous is None or counter > previous:
        state.update(progress=counter, progress_at=time.time())
    if inspected["owned_process_present"]:
        if status["status"] != "running":
            state.update(reason="terminal_state_with_live_process")
            return
        checked = gpu.timestamp(inspected["observed_at"])
        if checked > state.get("last_probe_at", 0):
            gpu.finish(state["claim_id"], OWNER, inspected, running=True)
            state["last_probe_at"] = checked
        state.update(
            phase="running",
            reason="suspected_stall"
            if time.time() - state["progress_at"] > contract.get("stall_seconds", 1800)
            else "progressing"
            if counter > 0
            else "running_no_increment",
        )
        return
    if status["status"] == "running":
        state.update(reason="process_missing_requires_review")
        return
    exit_file = job / "LAUNCH_EXIT.json"
    if not exit_file.is_file():
        state.update(reason="launcher_exit_unconfirmed")
        return
    exited = read(exit_file)
    state.setdefault("terminal_seen_at", time.time())
    if gpu.timestamp(inspected["observed_at"]) <= max(
        state["terminal_seen_at"], gpu.timestamp(exited["ended_at"])
    ):
        state.update(reason="waiting_post_exit_gpu_probe")
        return
    if status["status"] == "completed" and (
        counter < contract["expected_progress"]
        or status.get("coverage_complete") is not True
    ):
        state.update(reason="output_coverage_incomplete")
        return
    if exited["exit_code"] != 0 and status["status"] == "completed":
        state.update(reason="launcher_status_conflict")
        return
    gpu.finish(state["claim_id"], OWNER, inspected)
    state.update(
        phase=status["status"],
        ended_at=time.time(),
        reason="awaiting_evidence_review"
        if status["status"] == "completed"
        else "failure_retained",
    )


def scan_once():
    cfg = config()
    health = {
        "last_scan_at": time.time(),
        "enabled": bool(cfg.get("enabled")),
        "dispatch_enabled": bool(cfg.get("dispatch_enabled")),
        "resources": [],
        "projects": [],
        "tasks": [],
    }
    obs = observations()
    attempts_path = STATE_HOME / "PROBE_ATTEMPTS.json"
    attempts = read(attempts_path) if attempts_path.is_file() else {}
    for entry in gpu.registry()["resources"]:
        sid = entry["resource_id"]
        result = {
            "resource_id": sid,
            "state": attempts.get(sid, {}).get("state", "unverified"),
        }
        if (
            cfg.get("enabled")
            and cfg.get("probe_enabled")
            and time.time() - attempts.get(sid, {}).get("at", 0) >= 60
        ):
            attempts[sid] = {"at": time.time(), "state": "probing"}
            write(attempts_path, attempts)
            try:
                fresh = gpu_probe.probe(entry)
                gpu.observe(fresh)
                result["state"] = "observed"
            except (OSError, ValueError, KeyError, subprocess.SubprocessError):
                result["state"] = "access_or_sensor_blocked"
            attempts[sid]["state"] = result["state"]
            write(attempts_path, attempts)
        health["resources"].append(result)
    obs = observations()
    all_jobs = jobs()
    receipts = evidence.snapshot().get("events", [])
    known = {p["project_id"] for p in evidence.projects()}
    blocked = {
        r["resource_id"]
        for r in health["resources"]
        if r["state"] == "access_or_sensor_blocked"
    }
    for job, contract, state in all_jobs:
        try:
            if contract["project_id"] not in known:
                state.update(reason="project_unregistered")
            elif state["phase"] in {"submitted", "running", "launch_uncertain"}:
                if contract["request"]["resource_id"] in blocked:
                    state.update(reason="gpu_access_blocked")
                else:
                    reconcile(job, contract, state, obs)
        except (OSError, ValueError, KeyError, TypeError, StopIteration):
            state.update(reason="evidence_or_identity_unconfirmed")
        write(job / "STATE.json", state)
    for job, contract, state in sorted(
        all_jobs, key=lambda row: row[1]["request"]["priority"]
    ):
        if state["phase"] == "queued" and cfg.get("enabled"):
            try:
                if contract["request"]["resource_id"] in blocked:
                    state.update(reason="gpu_access_blocked")
                elif dependencies_ready(contract, all_jobs, receipts):
                    launch(job, contract, state, cfg)
                else:
                    state.update(reason="waiting_predecessor_gate")
            except (OSError, ValueError, KeyError, TypeError, StopIteration):
                state.update(reason="contract_or_authorization_changed")
            write(job / "STATE.json", state)
        health["tasks"].append(
            {
                "project_id": contract["project_id"],
                "task_id": contract["task_id"],
                "run_id": contract["run_id"],
                "phase": state["phase"],
                "reason": state.get("reason"),
                "progress": state.get("progress"),
            }
        )
    for p in evidence.projects():
        pid = p["project_id"]
        tasks = [t for t in health["tasks"] if t["project_id"] == pid]
        updates = [e for e in receipts if e["project_id"] == pid]
        settings = Path(p["integration_dir"]) / "dispatch/project.json"
        mode = (
            read(settings).get("mode", "observe_only")
            if settings.is_file()
            else "observe_only"
        )
        accepted = {
            e["run_id"]
            for e in updates
            if e["sync_state"] in {"main_ready", "clue_ready"}
        }
        state = (
            "progressing"
            if any(t.get("reason") == "progressing" for t in tasks)
            else "attention"
            if any(
                t.get("reason")
                in {
                    "suspected_stall",
                    "process_missing_requires_review",
                    "evidence_or_identity_unconfirmed",
                    "gpu_access_blocked",
                    "output_coverage_incomplete",
                    "contract_or_authorization_changed",
                    "status_preexists_requires_reconciliation",
                    "terminal_state_with_live_process",
                }
                for t in tasks
            )
            else "waiting"
            if any(t["phase"] == "queued" for t in tasks)
            else "awaiting_review"
            if any(
                t["phase"] == "completed" and t["run_id"] not in accepted for t in tasks
            )
            else "needs_successor"
            if any(t["phase"] == "completed" for t in tasks)
            else "source_only"
            if updates
            else "unknown"
        )
        health["projects"].append(
            {
                "project_id": pid,
                "state": state,
                "mode": mode,
                "registered_tasks": len(tasks),
                "has_source_updates": bool(updates),
            }
        )
    write(STATE_HOME / "STATUS.json", health)
    return health


def snapshot():
    path = STATE_HOME / "STATUS.json"
    if not path.is_file():
        return {
            "state": "not_running",
            "projects": [],
            "tasks": [],
            "resources": [],
            "revision": "empty",
        }
    try:
        data = read(path)
        if config().get("enabled") is not True:
            return {
                "state": "disabled",
                "dispatch_enabled": False,
                "projects": [],
                "tasks": [],
                "resources": [],
                "revision": "disabled",
            }
        data["state"] = (
            "unavailable"
            if data.get("last_error")
            else "healthy"
            if time.time() - data["last_scan_at"] < 150
            else "stale"
        )
        if data["state"] != "healthy":
            for item in data.get("projects", []):
                item["state"] = "unknown"
        data["revision"] = gpu.fingerprint(data)
        return data
    except (OSError, ValueError, KeyError, TypeError):
        return {
            "state": "unavailable",
            "projects": [],
            "tasks": [],
            "resources": [],
            "revision": "unavailable",
        }


def watch(stop, interval=20):
    with ownership():
        while not stop.is_set():
            try:
                scan_once()
            except (OSError, ValueError, KeyError, TypeError, StopIteration):
                print("Research supervisor: local state requires review", flush=True)
                write(
                    STATE_HOME / "STATUS.json",
                    {
                        "last_scan_at": time.time(),
                        "last_error": "local_state_requires_review",
                        "projects": [],
                        "tasks": [],
                        "resources": [],
                    },
                )
            stop.wait(interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["watch", "scan", "status", "register"])
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    if args.command == "watch":
        watch(threading.Event())
    elif args.command == "register":
        print(gpu.encoded(register(args.file)))
    elif args.command == "status":
        print(gpu.encoded(snapshot()))
    else:
        with ownership():
            print(gpu.encoded(scan_once()))


if __name__ == "__main__":
    main()
