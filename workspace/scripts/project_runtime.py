"""Project-owned execution envelopes. Local files only; never launches or probes."""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

import experiment_sync as sync
import resource_coordinator as gpu

NAME = "runtime/PROJECT_STATE.json"
TERMINAL = {"completed", "failed"}


def project(sid):
    gpu.identity(sid)
    return next((p for p in sync.projects() if p["project_id"] == sid), None)


def path_for(p):
    path = Path(p["integration_dir"]) / NAME
    if Path(p["source_root"]).resolve() not in path.resolve().parents:
        raise ValueError("Runtime path escapes project")
    return path


def initial(p):
    return {
        "schema_version": 1,
        "project_id": p["project_id"],
        "binding": sync.binding(p),
        "revision": 0,
        "control": "uninitialized",
        "updated_at": None,
        "runs": {},
    }


def read(p):
    path = path_for(p)
    data = gpu.load(path) if path.exists() else initial(p)
    if (
        data.get("schema_version") != 1
        or data.get("project_id") != p["project_id"]
        or data.get("binding") != sync.binding(p)
        or data.get("control") not in {"uninitialized", "active", "paused", "stopped"}
        or not isinstance(data.get("runs"), dict)
        or len(data["runs"]) > 500
    ):
        raise ValueError("Invalid or rebound runtime state")
    gpu.integer(data.get("revision"), 0)
    for rid, run in data["runs"].items():
        gpu.identity(rid)
        gpu.object_value(run)
        if (
            run.get("run_id") != rid
            or run.get("phase")
            not in {
                "prepared",
                "reserved",
                "launch_uncertain",
                "running",
                "scoring",
                "completed",
                "failed",
            }
            or not isinstance(run.get("sources"), dict)
            or set(run["sources"]) != {"main_table", "plan", "authorization"}
            or not isinstance(run.get("main_table_version"), str)
        ):
            raise ValueError("Invalid run envelope")
        gpu.identity(run.get("owner"))
        gpu.integer(run.get("freshness_seconds"), 30, 86400)
        for key in ("heartbeat_at", "authorization_valid_until", "prepared_at"):
            gpu.timestamp(run[key])
        if run.get("observation") is not None:
            gpu.object_value(run["observation"])
        if run.get("claim_id") is not None:
            gpu.identity(run["claim_id"])
    return data


def save(p, data):
    data["revision"] += 1
    data["updated_at"] = sync.now()
    body = sync.encoded(data).encode()
    if len(body) > sync.LIMIT:
        raise ValueError("Runtime capacity exceeded; archive explicitly")
    sync.atomic_write(path_for(p), body)
    os.chmod(path_for(p), 0o600)


@contextmanager
def locked(sid, expected=None):
    p = project(sid)
    if not p:
        raise ValueError("Project must be registered before runtime maintenance")
    path = path_for(p)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Runtime cannot be a link")
    descriptor = os.open(
        path.parent / ".state.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600
    )
    with os.fdopen(descriptor, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read(p)
        if expected is not None and data["revision"] != gpu.integer(expected, 0):
            raise ValueError("State changed; reread before writing")
        yield p, data


def pin(p, reference):
    # Existing bounded source validator verifies the supplied SHA, never copies text.
    _, _, matches = sync.source(p, reference)
    if not matches:
        raise ValueError("Source SHA changed; reconcile before advancing")
    return {"path": reference["path"], "sha256": reference["sha256"]}


def run_for(data, rid, owner):
    run = data["runs"].get(gpu.identity(rid))
    if not run or run.get("owner") != gpu.identity(owner):
        raise ValueError("Run owner mismatch or missing prepared state")
    return run


def prepare(record):
    with locked(record["project_id"], record["expected_revision"]) as (p, data):
        rid, owner = gpu.identity(record["run_id"]), gpu.identity(record["owner"])
        if data["control"] in {"paused", "stopped"}:
            raise ValueError("Project is paused or stopped")
        if rid in data["runs"]:
            raise ValueError(
                "Run identity already registered; reconcile instead of preparing again"
            )
        valid_until = record["authorization_valid_until"]
        if gpu.timestamp(valid_until) <= time.time():
            raise ValueError("Authorization expired")
        sources = {
            key: pin(p, record["sources"][key])
            for key in ("main_table", "plan", "authorization")
        }
        table = record["main_table_version"]
        if not isinstance(table, str) or not 1 <= len(table) <= 128:
            raise ValueError("Main table version required")
        ttl = gpu.integer(record.get("freshness_seconds", 300), 30, 86400)
        status_path = record.get("status_path")
        if status_path is not None:
            candidate = (Path(p["source_root"]) / status_path).resolve()
            if (
                Path(p["source_root"]).resolve() not in candidate.parents
                or candidate.suffix != ".json"
            ):
                raise ValueError("Status path must be a project-local JSON summary")
        data["runs"][rid] = {
            "run_id": rid,
            "owner": owner,
            "phase": "prepared",
            "sources": sources,
            "main_table_version": table,
            "authorization_valid_until": valid_until,
            "freshness_seconds": ttl,
            "prepared_at": sync.now(),
            "heartbeat_at": sync.now(),
            "claim_id": None,
            "launch_recorded_at": None,
            "observation": None,
            "last_progress_at": None,
            "status_path": status_path,
        }
        if data["control"] == "uninitialized":
            data["control"] = "active"
        save(p, data)
        return {"revision": data["revision"], "phase": "prepared", "started": False}


def age_ok(stamp, ttl):
    return stamp is not None and -5 <= time.time() - gpu.timestamp(stamp) <= ttl


def guard(p, data, req):
    run = run_for(data, req["run_id"], req["owner"])
    if data["control"] != "active" or run["phase"] != "prepared":
        raise ValueError(
            "Active prepared project state required before GPU reservation"
        )
    if (
        not age_ok(run["heartbeat_at"], run["freshness_seconds"])
        or gpu.timestamp(run["authorization_valid_until"]) <= time.time()
    ):
        raise ValueError("Project intent stale or authorization expired")
    for ref in run["sources"].values():
        pin(p, ref)
    return run


def preflight(intent):
    with locked(intent["project_id"]) as (p, data):
        run = run_for(data, intent["run_id"], intent["owner"])
        # Reconciliation is allowed, but reserve-idle never grants a second launch.
        if run["claim_id"]:
            return
        guard(p, data, intent)


@contextmanager
def admission(req):
    """Registered projects cannot bypass prepared-state validation via acquire."""
    if not project(req["project_id"]):
        # Legacy non-platform callers retain their original ledger contract.
        yield None
        return
    with locked(req["project_id"]) as (p, data):
        run = guard(p, data, req)
        yield run
        run["claim_id"] = req["request_id"]
        run["phase"] = "reserved"
        save(p, data)


def claim_for(run, sid):
    if not run["claim_id"] or not (gpu.HOME / "coordination.sqlite").is_file():
        raise ValueError("GPU claim missing")
    with gpu.transaction(readonly=True) as db:
        row = db.execute(
            "SELECT record,state FROM claims WHERE id=?", (run["claim_id"],)
        ).fetchone()
    if not row:
        raise ValueError("GPU claim missing")
    claim = json.loads(row[0])
    if any(
        claim[k] != v
        for k, v in (
            ("project_id", sid),
            ("run_id", run["run_id"]),
            ("owner", run["owner"]),
        )
    ):
        raise ValueError("GPU claim conflicts with project state")
    return claim, row[1]


def inspect_launch(claim):
    if claim["reserved_until"] <= time.time():
        raise ValueError("Reservation expired; reconcile before launch")
    registry = gpu.registry()
    shared = gpu.memory_sharing(claim)
    with gpu.transaction(readonly=True) as db:
        samples = [
            json.loads(body)
            for (body,) in db.execute("SELECT record FROM observations")
        ]
        active = [
            json.loads(body)
            for (body,) in db.execute(
                "SELECT record FROM claims WHERE state!='released' AND id!=?",
                (claim["claim_id"],),
            )
        ]
    for uuid in claim["device_uuids"]:
        matching = [s for s in samples if any(d["uuid"] == uuid for d in s["devices"])]
        if not matching or any(
            s["machine_id"] != claim["machine_id"] for s in matching
        ):
            raise ValueError("Reserved physical identity changed or disappeared")
        latest_at = max(gpu.timestamp(s["observed_at"]) for s in matching)
        for sample in matching:
            if gpu.timestamp(sample["observed_at"]) != latest_at:
                continue
            gpu.fresh(sample["observed_at"])
            if sample.get("_resource_sha256") != gpu.fingerprint(
                gpu.resource(registry, sample["resource_id"])
            ):
                raise ValueError("Physical sensor binding changed")
            device = next(d for d in sample["devices"] if d["uuid"] == uuid)
            if not gpu.device_fits(gpu.device_observation(device, sample), claim, active, shared):
                raise ValueError("Reserved device is no longer available")
    selected = next(
        (s for s in samples if s["resource_id"] == claim["resource_id"]), None
    )
    if (
        not selected
        or selected["machine_id"] != claim["machine_id"]
        or not set(claim["device_uuids"]) <= {d["uuid"] for d in selected["devices"]}
    ):
        raise ValueError("Launch entry no longer exposes reserved physical devices")
    gpu.fresh(selected["observed_at"])
    if selected.get("_resource_sha256") != gpu.fingerprint(
        gpu.resource(registry, claim["resource_id"])
    ):
        raise ValueError("Launch entry registration changed")


def mutate(record, action):
    with locked(record["project_id"], record["expected_revision"]) as (p, data):
        if action == "control":
            if record["control"] not in {"active", "paused", "stopped"}:
                raise ValueError("Invalid project control")
            data["control"] = record["control"]
        else:
            run = run_for(data, record["run_id"], record["owner"])
            if action == "heartbeat":
                run["heartbeat_at"] = sync.now()
            elif action == "begin-launch":
                if data["control"] != "active" or run["phase"] != "reserved":
                    raise ValueError("Launch already attempted or project paused")
                if (
                    not age_ok(run["heartbeat_at"], run["freshness_seconds"])
                    or gpu.timestamp(run["authorization_valid_until"]) <= time.time()
                ):
                    raise ValueError("Launch intent stale or authorization expired")
                for ref in run["sources"].values():
                    pin(p, ref)
                claim, state = claim_for(run, p["project_id"])
                if state != "reserved":
                    raise ValueError("Claim no longer reserved")
                inspect_launch(claim)
                run["phase"] = "launch_uncertain"
                run["launch_recorded_at"] = sync.now()
            elif action == "observe":
                if not run["launch_recorded_at"]:
                    raise ValueError("Record launch attempt before claiming execution")
                ref = pin(p, record["source"])
                if (
                    run.get("status_path")
                    and (Path(p["source_root"]) / ref["path"]).resolve()
                    != (Path(p["source_root"]) / run["status_path"]).resolve()
                ):
                    raise ValueError(
                        "Observation must use the bound canonical status source"
                    )
                _, body, matches = sync.source(p, ref)
                if not matches:
                    raise ValueError("Observation changed during ingestion")
                summary = json.loads(body)
                if summary.get("run_id") != run["run_id"]:
                    raise ValueError("Observation run mismatch")
                observed = summary["observed_at"]
                if (
                    not age_ok(observed, run["freshness_seconds"])
                    or gpu.timestamp(observed)
                    < gpu.timestamp(run["launch_recorded_at"])
                    or (
                        run["observation"]
                        and gpu.timestamp(observed)
                        <= gpu.timestamp(run["observation"]["observed_at"])
                    )
                ):
                    raise ValueError(
                        "Observation is stale or not newer than prior observation"
                    )
                phase = summary["status"]
                if phase not in {"running", "scoring", "completed", "failed"}:
                    raise ValueError("Invalid execution phase")
                if run["phase"] in TERMINAL and phase != run["phase"]:
                    raise ValueError("Terminal run cannot be silently restarted")
                completed = gpu.integer(summary["completed"], 0)
                target = gpu.integer(summary["target"])
                old = run["observation"]
                if completed > target or (
                    old and (target != old["target"] or completed < old["completed"])
                ):
                    raise ValueError(
                        "Progress regression or changed target; preserve run protocol"
                    )
                if phase == "running":
                    processes = summary.get("gpu_processes", [])
                    if not completed or not summary.get("boot_id") or not processes:
                        raise ValueError(
                            "Running requires actual output and process birth identity"
                        )
                    for proc in processes:
                        gpu.integer(proc["pid"])
                        if not str(proc.get("start_ticks", "")).isdigit():
                            raise ValueError("Stable process birth identity required")
                if phase in {"scoring", "completed"} and (
                    completed != target or summary.get("coverage_complete") is not True
                ):
                    raise ValueError("Full output coverage required")
                if phase == "completed" and summary.get("scoring_complete") is not True:
                    raise ValueError(
                        "Scoring unfinished; completion is not yet established"
                    )
                if not old or completed > old["completed"] or phase != old["status"]:
                    run["last_progress_at"] = observed
                run["observation"] = {
                    "source": ref,
                    "observed_at": observed,
                    "completed": completed,
                    "target": target,
                    "status": phase,
                }
                run["phase"] = phase
                run["heartbeat_at"] = sync.now()
            else:
                raise ValueError("Unknown runtime action")
        save(p, data)
        return {
            "revision": data["revision"],
            "started": False,
            "launch_allowed": action == "begin-launch",
            "phase": run["phase"] if action != "control" else data["control"],
        }


def projected(p, data):
    runs, known = [], set()
    for rid, run in data["runs"].items():
        gpu.identity(rid)
        status = run["phase"]
        health = (
            "current"
            if age_ok(run["heartbeat_at"], run["freshness_seconds"])
            else "stale"
        )
        obs = run.get("observation")
        issues = []
        try:
            for ref in run["sources"].values():
                pin(p, ref)
            if obs:
                pin(p, obs["source"])
                if not age_ok(obs["observed_at"], run["freshness_seconds"]):
                    health = "stale"
                if status == "running" and not age_ok(
                    run["last_progress_at"], run["freshness_seconds"]
                ):
                    issues.append("no_recent_output")
            if run["claim_id"]:
                claim, claim_state = claim_for(run, p["project_id"])
                known.add(claim["claim_id"])
                if (
                    status in {"prepared", "reserved", "launch_uncertain", "running"}
                    and claim_state == "released"
                ) or (status == "prepared"):
                    issues.append("claim_phase_conflict")
                if status == "running" and obs:
                    _, body, matches = sync.source(p, obs["source"])
                    if not matches:
                        raise ValueError("Observation changed during projection")
                    summary = json.loads(body)
                    with gpu.transaction(readonly=True) as db:
                        sensor_row = db.execute(
                            "SELECT record FROM observations WHERE resource=?",
                            (claim["resource_id"],),
                        ).fetchone()
                    sensor = json.loads(sensor_row[0]) if sensor_row else {}
                    if not age_ok(sensor.get("observed_at"), gpu.FRESH_SECONDS):
                        health = "stale"
                    elif (
                        sensor.get("boot_id") != summary["boot_id"]
                        or sensor.get("machine_id") != claim["machine_id"]
                        or sensor.get("_resource_sha256")
                        != gpu.fingerprint(
                            gpu.resource(gpu.registry(), claim["resource_id"])
                        )
                        or not set(claim["device_uuids"])
                        <= {d["uuid"] for d in sensor["devices"]}
                    ):
                        issues.append("process_identity_conflict")
                    else:
                        actual = {
                            (proc["pid"], str(proc.get("start_ticks")))
                            for proc in sensor.get("processes", [])
                            if proc.get("uuid") in claim["device_uuids"]
                        }
                        if not all(
                            (proc["pid"], str(proc["start_ticks"])) in actual
                            for proc in summary["gpu_processes"]
                        ):
                            issues.append("process_identity_conflict")
            else:
                claim_state = "none"
                if status != "prepared":
                    issues.append("missing_claim")
        except (OSError, ValueError, TypeError, KeyError):
            claim_state = "unknown"
            issues.append("source_or_claim_invalid")
        if status == "launch_uncertain":
            issues.append("launch_outcome_unknown")
        runs.append(
            {
                "run_id": rid,
                "phase": status,
                "health": "conflict" if issues else health,
                "issues": issues,
                "main_table_version": run["main_table_version"],
                "heartbeat_at": run["heartbeat_at"],
                "observed_at": obs["observed_at"] if obs else None,
                "last_progress_at": run["last_progress_at"],
                "completed": obs["completed"]
                if obs and health == "current" and not issues
                else None,
                "target": obs["target"] if obs else None,
                "resource_state": claim_state,
                "evidence_state": "use_experiment_sync_receipt",
            }
        )
    # A launch which crashed between ledger commit and file commit must stay visible.
    orphan = False
    if (gpu.HOME / "coordination.sqlite").is_file():
        with gpu.transaction(readonly=True) as db:
            orphan = any(
                json.loads(body)["project_id"] == p["project_id"] and cid not in known
                for cid, body in db.execute(
                    "SELECT id,record FROM claims WHERE state!='released'"
                )
            )
    health = (
        "uninitialized"
        if not runs
        else (
            "conflict"
            if any(r["health"] == "conflict" for r in runs)
            else "stale"
            if any(r["health"] == "stale" for r in runs)
            else "current"
        )
    )
    if orphan:
        health = "conflict"
    return {
        "project_id": p["project_id"],
        "report_id": p.get("report_id"),
        "revision": data["revision"],
        "control": data["control"],
        "health": health,
        "orphan_claim": orphan,
        "runs": runs,
        "updated_at": data["updated_at"],
        "scheduling_eligible": False,
    }


def snapshot():
    rows = []
    try:
        entries = sync.projects()
    except (OSError, ValueError, TypeError, KeyError):
        return {"state": "unknown", "projects": [], "revision": "invalid-registry"}
    for p in entries:
        try:
            rows.append(projected(p, read(p)))
        except (OSError, ValueError, TypeError, KeyError):
            rows.append(
                {
                    "project_id": p["project_id"],
                    "health": "unknown",
                    "runs": [],
                    "scheduling_eligible": False,
                }
            )
    return {
        "state": "read_only",
        "projects": rows,
        "revision": sync.digest(sync.encoded(rows).encode()),
    }


def scan_once():
    """Consume only explicitly bound local summaries; no SSH, heartbeat or launch."""
    for p in sync.projects():
        try:
            run_ids = list(read(p)["runs"])
        except (OSError, ValueError, TypeError, KeyError):
            continue
        for rid in run_ids:
            try:
                data = read(p)
                run = data["runs"][rid]
                if not run.get("status_path") or not run.get("launch_recorded_at"):
                    continue
                _, body, _ = sync.source(p, {"path": run["status_path"], "sha256": ""})
                sha = sync.digest(body)
                if (run.get("observation") or {}).get("source", {}).get(
                    "sha256"
                ) == sha:
                    continue
                mutate(
                    {
                        "project_id": p["project_id"],
                        "run_id": run["run_id"],
                        "owner": run["owner"],
                        "expected_revision": data["revision"],
                        "source": {"path": run["status_path"], "sha256": sha},
                    },
                    "observe",
                )
            except (OSError, ValueError, TypeError, KeyError):
                # One invalid branch must not hide another branch's new output.
                continue


def watch(stop, interval=20):
    while not stop.is_set():
        try:
            scan_once()
        except (OSError, ValueError, TypeError, KeyError, sqlite3.Error):
            pass  # Read API independently invalidates changed/unavailable sources.
        stop.wait(interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "status",
            "init",
            "prepare",
            "heartbeat",
            "observe",
            "begin-launch",
            "control",
        ],
    )
    parser.add_argument("--project")
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    if args.action == "status":
        result = snapshot()
    elif args.action == "init":
        with locked(args.project) as (p, data):
            if not path_for(p).exists():
                save(p, data)
            result = {"revision": data["revision"], "control": data["control"]}
    else:
        record = gpu.load(args.file)
        result = (
            prepare(record) if args.action == "prepare" else mutate(record, args.action)
        )
    print(sync.encoded(result))


if __name__ == "__main__":
    main()
