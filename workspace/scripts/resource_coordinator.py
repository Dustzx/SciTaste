"""Private GPU admission with optional explicit sensor refresh. No launcher or preemption."""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import hashlib
import itertools
import json
import os
import re
import sqlite3
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

import hardware_projection

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("SCITASTE_RESOURCE_HOME", ROOT / "private/resources"))
FRESH_SECONDS = 120
IDENTITY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def identity(value):
    if not isinstance(value, str) or not IDENTITY.fullmatch(value):
        raise ValueError("Invalid local identity")
    return value


def object_value(value):
    if not isinstance(value, dict):
        raise ValueError("Expected object")  # noqa: TRY004
    return value


def integer(value, minimum=1, maximum=10**9):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError("Invalid bounded integer")
    return value


def timestamp(value):
    stamp = dt.datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("Timestamp requires timezone")
    return stamp.timestamp()


def fresh(value):
    stamp = timestamp(value)
    if not -5 <= time.time() - stamp <= FRESH_SECONDS:
        raise ValueError("Fresh local observation required")
    return stamp


def load(path):
    path = Path(path)
    if path.is_symlink() or path.stat().st_size > 256 * 1024:
        raise ValueError("Unsafe or oversized coordination record")
    return object_value(json.loads(path.read_text()))


def registry():
    path = HOME / "registry.json"
    if not path.is_file():
        return {"schema_version": 1, "resources": [], "storage_pools": []}
    data = load(path)
    resources, pools = data.get("resources", []), data.get("storage_pools", [])
    if data.get("schema_version") != 1 or not isinstance(resources, list) or len(resources) > 100:
        raise ValueError("Invalid private resource registry")
    seen = set()
    for row in resources:
        object_value(row)
        sid = identity(row.get("resource_id"))
        if sid in seen or row.get("availability") not in {"long_term", "until"}:
            raise ValueError("Duplicate resource or invalid availability")
        seen.add(sid)
        if row["availability"] == "until":
            timestamp(row["available_until"])
    if not isinstance(pools, list) or len(pools) > 100:
        raise ValueError("Invalid storage pool list")
    return data


@contextmanager
def transaction(readonly=False):
    path = HOME / "coordination.sqlite"
    if readonly:
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=10)
    else:
        HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
        if HOME.is_symlink() or path.is_symlink():
            raise ValueError("Coordination state cannot be a symbolic link")
        os.chmod(HOME, 0o700)
        descriptor = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        os.close(descriptor)
        os.chmod(path, 0o600)
        db = sqlite3.connect(path, timeout=30)
        db.executescript("""
          CREATE TABLE IF NOT EXISTS observations(resource TEXT PRIMARY KEY, record TEXT);
          CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY, record TEXT, state TEXT);
          CREATE TABLE IF NOT EXISTS claims(id TEXT PRIMARY KEY, request TEXT UNIQUE,
            record TEXT, state TEXT);
          CREATE TABLE IF NOT EXISTS history(at REAL, action TEXT, identity TEXT, record TEXT);
        """)
        db.execute("BEGIN IMMEDIATE")
    try:
        yield db
        if not readonly:
            db.commit()
    except BaseException:
        if not readonly:
            db.rollback()
        raise
    finally:
        db.close()


def audit(db, action, sid, record):
    db.execute(
        "INSERT INTO history VALUES(?,?,?,?)",
        (time.time(), action, sid, encoded(record)),
    )


def resource(data, sid):
    return next(row for row in data["resources"] if row["resource_id"] == sid)


def fingerprint(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()


def memory_sharing(record):
    """Explicit project-local user authorization; exclusive remains the default."""
    mode = record.get("sharing_mode", "exclusive")
    if mode not in {"exclusive", "memory_budgeted"}:
        raise ValueError("Unknown GPU sharing mode")
    if mode == "exclusive":
        return False
    import project_runtime

    project = project_runtime.project(record["project_id"])
    if not project:
        # A legacy caller may bind ONLY a source root in the same private
        # resource registry. This is not platform enrollment and cannot grant
        # PROJECT_STATE/launch authority or change existing exclusive callers.
        roots = object_value(registry().get("legacy_project_bindings", {}))
        bound = roots.get(record["project_id"])
        if not isinstance(bound, dict) or not isinstance(bound.get("source_root"), str):
            raise ValueError("Memory sharing requires a bound project and user source")
        root = Path(bound["source_root"])
        if not root.is_absolute() or not root.is_dir() or root.resolve() != root:
            raise ValueError("Legacy sharing root must be an explicit real directory")
        if record.get("colocation_scope") != "same_project_owner":
            raise ValueError("Legacy sharing is restricted to the same project and owner")
        project = {"source_root": str(root)}
    reference = object_value(record.get("sharing_authorization"))
    project_runtime.pin(project, reference)
    authority = load(Path(project["source_root"]) / reference["path"])
    allowed = record.get("allowed_resource_ids", [record.get("resource_id")])
    if (
        authority.get("allow_colocation_with_existing_budgeted_claims") is not True
        or authority.get("project_id") != record["project_id"]
        or not set(allowed).issubset(set(authority.get("allowed_resource_ids", [])))
        or not isinstance(authority.get("user_instruction"), str)
        or not authority["user_instruction"].strip()
    ):
        raise ValueError("Explicit user-authorized colocation scope required")
    if record.get("colocation_scope") == "same_project_owner" and (
        authority.get("same_project_owner_only") is not True
        or authority.get("owner") != record.get("owner")
    ):
        raise ValueError("Same-project colocation needs explicit owner-bound authority")
    if "colocation_peer_run_prefix" in record:
        identity(record["colocation_peer_run_prefix"])
    if record.get("credit_own_resident_memory", False) is not False and (
        record.get("credit_own_resident_memory") is not True
        or authority.get("allow_verified_own_resident_credit") is not True
    ):
        raise ValueError("Verified resident credit needs explicit scoped authorization")
    return True


def device_observation(device, sample):
    return {**device, "_sample": sample}


def resident_credit(device, req, overlap):
    """Count already resident OWN memory once; all peak budgets stay intact."""
    if not req.get("credit_own_resident_memory"):
        return 0
    sample = device.get("_sample", {})
    try:
        fresh(sample["observed_at"])
    except (ValueError, KeyError, TypeError):
        return 0
    credited = set()
    total = 0
    for claim in overlap:
        if any(claim.get(k) != req.get(k) for k in ("project_id", "owner")):
            continue
        proof = claim.get("execution_proof", {})
        try:
            fresh(proof["observed_at"])
        except (ValueError, KeyError, TypeError):
            continue
        if (
            proof.get("boot_id") != sample.get("boot_id")
            or not proof.get("boot_id")
            or proof.get("machine_id") != sample.get("machine_id")
            or proof.get("run_id") != claim.get("run_id")
            or proof.get("owned_process_present") is not True
        ):
            continue
        subtotal = 0
        for owned in proof.get("execution_processes", []):
            if owned.get("gpu_uuid") != device["uuid"]:
                continue
            found = [
                p
                for p in sample.get("processes", [])
                if p.get("uuid") == device["uuid"]
                and p.get("namespace_pid") == owned.get("pid")
                and p.get("start_ticks") == owned.get("start_ticks")
                and p.get("namespace_pid") is not None
                and p.get("start_ticks") is not None
            ]
            if len(found) != 1:
                continue
            process = found[0]
            key = (device["uuid"], process["pid"], process["start_ticks"])
            usage = process.get("used_memory_mb")
            if key in credited or type(usage) is not int or usage < 0:
                continue
            credited.add(key)
            subtotal += usage
        total += min(subtotal, claim["peak_memory_mb"])
    # Guard inconsistent sensors. Unknown/foreign processes get no credit.
    return min(total, device["total_memory_mb"] - device["free_memory_mb"])


def device_fits(gpu, req, active, shared):
    """Conservatively retain FULL old budgets in addition to actual used memory.

    No claim's peak is reduced to its momentary footprint. Double counting
    already allocated memory is the default. An explicitly authorized request
    may count verified fresh own resident memory once; unknown/foreign
    processes retain the conservative full-budget accounting.
    """
    if not gpu:
        return False
    overlap = [c for c in active if gpu["uuid"] in c["physical_devices"]]
    if not shared and (gpu["occupied"] or overlap):
        return False
    # Incoming opt-in sharing cannot override an existing exclusive claim.
    # Claims made before sharing was introduced remain exclusive by default.
    if shared and any(c.get("sharing_mode", "exclusive") != "memory_budgeted" for c in overlap):
        return False
    needed = req["peak_memory_mb"] + req["headroom_mb"]
    if shared:
        if req.get("colocation_scope") == "same_project_owner":
            if any(
                c["project_id"] != req["project_id"] or c["owner"] != req["owner"] for c in overlap
            ):
                return False
            prefix = req.get("colocation_peer_run_prefix")
            if prefix is not None and any(not c["run_id"].startswith(prefix) for c in overlap):
                return False
            sample = gpu.get("_sample", {})
            actual = [p for p in sample.get("processes", []) if p.get("uuid") == gpu["uuid"]]
            verified = set()
            for claim in overlap:
                proof = claim.get("execution_proof", {})
                if proof.get("boot_id") != sample.get("boot_id"):
                    continue
                for process in proof.get("execution_processes", []):
                    if process.get("gpu_uuid") == gpu["uuid"]:
                        verified.add((str(process.get("pid")), str(process.get("start_ticks"))))
            if gpu["occupied"] and (
                not actual
                or any(
                    p.get("namespace_pid") is None
                    or p.get("start_ticks") is None
                    or (str(p["namespace_pid"]), str(p["start_ticks"])) not in verified
                    for p in actual
                )
            ):
                return False
        needed += sum(c["peak_memory_mb"] + c["headroom_mb"] for c in overlap)
        needed -= resident_credit(gpu, req, overlap)
    return gpu["free_memory_mb"] >= needed


def observe(record):
    object_value(record)
    sid = identity(record.get("resource_id"))
    entry = resource(registry(), sid)
    if record.get("_resource_sha256") and record["_resource_sha256"] != fingerprint(entry):
        raise ValueError("Observation was collected against a different resource registration")
    record = {**record, "_resource_sha256": fingerprint(entry)}
    checked = fresh(record["observed_at"])
    identity(record["machine_id"])
    devices = record["devices"]
    if not isinstance(devices, list) or not 1 <= len(devices) <= 64:
        raise ValueError("Explicit device inventory required")
    seen = set()
    for device in devices:
        object_value(device)
        uuid = identity(device.get("uuid"))
        if uuid in seen or type(device.get("occupied")) is not bool:
            raise ValueError("Duplicate or unknown device occupation")
        seen.add(uuid)
        total = integer(device["total_memory_mb"])
        integer(device["free_memory_mb"], 0, total)
    with transaction() as db:
        for (body,) in db.execute("SELECT record FROM observations"):
            other = json.loads(body)
            overlap = seen & {d["uuid"] for d in other["devices"]}
            if overlap and other["machine_id"] != record["machine_id"]:
                raise ValueError("Conflicting physical device identity requires explicit review")
            previous_devices = {d["uuid"]: d for d in other["devices"]}
            if any(
                d["uuid"] in overlap
                and previous_devices[d["uuid"]]["total_memory_mb"] != d["total_memory_mb"]
                for d in devices
            ):
                raise ValueError("Conflicting physical capacity requires review")
        previous = db.execute("SELECT record FROM observations WHERE resource=?", (sid,)).fetchone()
        if previous and timestamp(json.loads(previous[0])["observed_at"]) > checked:
            raise ValueError("Cannot replace observation with older evidence")
        db.execute("INSERT OR REPLACE INTO observations VALUES(?,?)", (sid, encoded(record)))
        audit(db, "observe", sid, record)
    return {"status": "observed", "resource_id": sid}


def enqueue(record):
    object_value(record)
    for key in ("request_id", "resource_id", "project_id", "run_id", "owner"):
        identity(record.get(key))
    resource(registry(), record["resource_id"])
    for key in ("authorization_ref", "main_table_ref"):
        if not isinstance(record.get(key), str) or not 1 <= len(record[key]) <= 1000:
            raise ValueError("Explicit authorization and scientific work references required")
    devices = record.get("device_uuids")
    if not isinstance(devices, list) or not devices or len(devices) != len(set(devices)):
        raise ValueError("Explicit distinct devices required")
    for uuid in devices:
        identity(uuid)
    integer(record.get("peak_memory_mb"))
    integer(record.get("headroom_mb"), 0)
    integer(record.get("expected_seconds"))
    integer(record.get("buffer_seconds"), 1)
    integer(record.get("priority"), 0, 100)
    memory_sharing(record)
    with transaction() as db:
        old = db.execute(
            "SELECT record,state FROM requests WHERE id=?", (record["request_id"],)
        ).fetchone()
        if old and old[0] != encoded(record):
            raise ValueError("Request identity already bound; create a new request")
        if not old:
            db.execute(
                "INSERT INTO requests VALUES(?,?,'queued')",
                (record["request_id"], encoded(record)),
            )
            audit(db, "enqueue", record["request_id"], record)
        elif old[1] == "cancelled":
            db.execute("UPDATE requests SET state='queued' WHERE id=?", (record["request_id"],))
            audit(db, "reenqueue", record["request_id"], record)
    return {"status": "queued_metadata_only", "request_id": record["request_id"]}


def acquire(request_id, owner):
    import project_runtime

    with transaction(readonly=True) as db:
        row = db.execute(
            "SELECT record FROM requests WHERE id=?", (identity(request_id),)
        ).fetchone()
    if not row:
        raise ValueError("Request missing")
    req = json.loads(row[0])
    with project_runtime.admission(req):
        return _acquire(request_id, owner)


def _acquire(request_id, owner):
    data = registry()
    with transaction() as db:
        row = db.execute(
            "SELECT record,state FROM requests WHERE id=?", (identity(request_id),)
        ).fetchone()
        if not row or row[1] != "queued":
            raise ValueError("Request is absent or already acquired")
        req = json.loads(row[0])
        if req["owner"] != owner:
            raise ValueError("Reservation belongs to another window")
        shared = memory_sharing(req)
        entry = resource(data, req["resource_id"])
        until = time.time() + req["expected_seconds"] + req["buffer_seconds"]
        if entry["availability"] == "until" and until > timestamp(entry["available_until"]):
            raise ValueError("Insufficient lease window")
        obs = db.execute(
            "SELECT record FROM observations WHERE resource=?", (req["resource_id"],)
        ).fetchone()
        if not obs:
            raise ValueError("Resource is unverified")
        obs = json.loads(obs[0])
        if obs.get("_resource_sha256") != fingerprint(entry):
            raise ValueError("Resource registration changed; observe again")
        fresh(obs["observed_at"])
        inventory = {d["uuid"]: d for d in obs["devices"]}
        keys = list(req["device_uuids"])
        active = [
            json.loads(r[0])
            for r in db.execute("SELECT record FROM claims WHERE state!='released'")
        ]
        samples = [json.loads(r[0]) for r in db.execute("SELECT record FROM observations")]
        for uuid in req["device_uuids"]:
            gpu = inventory.get(uuid)
            if gpu:
                matching = [
                    sample
                    for sample in samples
                    if any(d["uuid"] == uuid for d in sample["devices"])
                ]
                if any(sample["machine_id"] != obs["machine_id"] for sample in matching):
                    raise ValueError("Contradictory physical identity")
                latest = max(matching, key=lambda sample: timestamp(sample["observed_at"]))
                fresh(latest["observed_at"])
                tied = [
                    sample
                    for sample in matching
                    if timestamp(sample["observed_at"]) == timestamp(latest["observed_at"])
                ]
                for sample in tied:
                    if sample.get("_resource_sha256") != fingerprint(
                        resource(data, sample["resource_id"])
                    ):
                        raise ValueError("Latest physical observation registration changed")
                readings = [
                    next(d for d in sample["devices"] if d["uuid"] == uuid) for sample in tied
                ]
                gpu = {
                    **readings[0],
                    "occupied": any(d["occupied"] for d in readings),
                    "free_memory_mb": min(d["free_memory_mb"] for d in readings),
                    "_sample": tied[0],
                }
            if not device_fits(gpu, req, active, shared):
                raise ValueError("Device unavailable or memory headroom insufficient")
        if any(
            c["project_id"] == req["project_id"] and c["run_id"] == req["run_id"] for c in active
        ):
            raise ValueError("Project/run already owns an active reservation")
        if any(
            (not shared and set(keys) & set(c["physical_devices"]))
            or (c["resource_id"] == req["resource_id"] and c["machine_id"] != obs["machine_id"])
            for c in active
        ):
            raise ValueError("Physical device reserved or resource identity changed")
        # Only overlapping higher-priority requests can delay this admission.
        for (body,) in db.execute(
            "SELECT record FROM requests WHERE state='queued' AND id!=?", (request_id,)
        ):
            other = json.loads(body)
            other_obs = db.execute(
                "SELECT record FROM observations WHERE resource=?",
                (other["resource_id"],),
            ).fetchone()
            other_keys = set()
            if other_obs:
                other_obs = json.loads(other_obs[0])
                other_keys = set(other["device_uuids"])
            if other["priority"] < req["priority"] and (
                set(keys) & other_keys
                or (
                    other["resource_id"] == req["resource_id"]
                    and set(other["device_uuids"]) & set(req["device_uuids"])
                )
            ):
                raise ValueError("Higher-priority request awaits this device")
        claim = {
            **req,
            "claim_id": request_id,
            "machine_id": obs["machine_id"],
            "physical_devices": keys,
            "reserved_at": time.time(),
            "reserved_until": until,
            "registry_sha256": hashlib.sha256(encoded(data).encode()).hexdigest(),
            "observation_sha256": hashlib.sha256(encoded(obs).encode()).hexdigest(),
            "colocated_claim_ids": [
                c["claim_id"] for c in active if set(keys) & set(c["physical_devices"])
            ],
        }
        db.execute(
            "INSERT INTO claims VALUES(?,?,?,'reserved')",
            (request_id, request_id, encoded(claim)),
        )
        db.execute("UPDATE requests SET state='reserved' WHERE id=?", (request_id,))
        audit(db, "reserve", request_id, claim)
    return {"status": "reserved_not_started", "claim_id": request_id}


def finish(claim_id, owner, proof, running=False):
    object_value(proof)
    checked = fresh(proof["observed_at"])
    if not isinstance(proof.get("observer"), str) or not proof["observer"]:
        raise ValueError("Named source inspection required")
    with transaction() as db:
        row = db.execute(
            "SELECT record,state FROM claims WHERE id=?", (identity(claim_id),)
        ).fetchone()
        if not row or row[1] == "released":
            raise ValueError("No active claim")
        claim = json.loads(row[0])
        if claim["owner"] != owner or proof.get("run_id") != claim["run_id"]:
            raise ValueError("Claim owner/run mismatch")
        if (
            checked <= max(claim["reserved_at"], claim.get("last_inspected_at", 0))
            or proof.get("machine_id") != claim["machine_id"]
            or set(proof.get("device_uuids", [])) != set(claim["device_uuids"])
        ):
            raise ValueError("Inspection does not cover this reservation")
        if running:
            if proof.get("owned_process_present") is not True:
                raise ValueError("Running requires observed owned process")
            state = "running"
        else:
            if proof.get("owned_process_absent") is not True:
                raise ValueError("Release requires inspection of owned process exit")
            state = "released"
        claim["last_inspected_at"] = checked
        if running and proof.get("execution_processes") and proof.get("boot_id"):
            claim["execution_proof"] = proof
        db.execute(
            "UPDATE claims SET state=?,record=? WHERE id=?",
            (state, encoded(claim), claim_id),
        )
        db.execute("UPDATE requests SET state=? WHERE id=?", (state, claim["request_id"]))
        audit(db, state, claim_id, proof)
    return {"status": state, "claim_id": claim_id}


def cancel(request_id, owner):
    with transaction() as db:
        row = db.execute(
            "SELECT record,state FROM requests WHERE id=?", (identity(request_id),)
        ).fetchone()
        if not row or row[1] != "queued" or json.loads(row[0])["owner"] != owner:
            raise ValueError("Only the owner can cancel a waiting request")
        db.execute("UPDATE requests SET state='cancelled' WHERE id=?", (request_id,))
        audit(db, "cancel", request_id, {})
    return {"status": "cancelled", "request_id": request_id}


def reserve_idle(intent, refresh=False):
    """Project-side selection only; never launches work or widens the allowed pool."""
    object_value(intent)
    for key in ("project_id", "run_id", "owner"):
        identity(intent.get(key))
    allowed = intent.get("allowed_resource_ids")
    if (
        not isinstance(allowed, list)
        or not allowed
        or len(allowed) > 100
        or len(allowed) != len(set(allowed))
    ):
        raise ValueError("Explicit allowed resource pool required")
    data = registry()
    entries = [resource(data, identity(sid)) for sid in allowed]
    count = integer(intent.get("device_count"), 1, 64)
    for key in ("peak_memory_mb", "expected_seconds", "buffer_seconds"):
        integer(intent.get(key))
    integer(intent.get("headroom_mb"), 0)
    integer(intent.get("priority"), 0, 100)
    for key in ("authorization_ref", "main_table_ref"):
        if not isinstance(intent.get(key), str) or not 1 <= len(intent[key]) <= 1000:
            raise ValueError("Authorization and scientific work binding required")
    import project_runtime

    project_runtime.preflight(intent)
    shared = memory_sharing(intent)
    successful = set(allowed)
    if refresh:
        import gpu_probe

        successful = set()
        for entry in entries:
            try:
                observe(gpu_probe.probe(entry))
                successful.add(entry["resource_id"])
            except (
                OSError,
                ValueError,
                KeyError,
                TypeError,
                subprocess.SubprocessError,
            ):
                pass  # Failed refresh cannot fall back to a prior available observation.
    run_key = fingerprint([intent["project_id"], intent["run_id"]])
    intent_key = fingerprint(intent)
    locks = HOME / "project-locks"
    locks.mkdir(parents=True, exist_ok=True, mode=0o700)
    if HOME.is_symlink() or locks.is_symlink():
        raise ValueError("Project allocation lock cannot be a link")
    descriptor = os.open(locks / run_key, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with transaction() as db:
            claims = [
                (json.loads(body), state)
                for body, state in db.execute("SELECT record,state FROM claims")
            ]
            for claim, state in claims:
                if (
                    claim["project_id"] == intent["project_id"]
                    and claim["run_id"] == intent["run_id"]
                ):
                    if (
                        state == "released"
                        or claim["owner"] != intent["owner"]
                        or claim.get("allocation_intent") != intent_key
                    ):
                        raise ValueError("Run already has a different or completed allocation")
                    return allocation_result(claim, existing=True)
            active = [claim for claim, state in claims if state != "released"]
            samples = {
                sid: json.loads(body)
                for sid, body in db.execute("SELECT resource,record FROM observations")
            }
        candidates = []
        for order, entry in enumerate(entries):
            sid = entry["resource_id"]
            obs = samples.get(sid)
            if (
                sid not in successful
                or not obs
                or obs.get("_resource_sha256") != fingerprint(entry)
            ):
                continue
            try:
                fresh(obs["observed_at"])
            except (ValueError, TypeError):
                continue
            available = [
                d
                for d in obs["devices"]
                if device_fits(device_observation(d, obs), intent, active, shared)
            ]
            available.sort(key=lambda d: (d["free_memory_mb"], d["uuid"]))
            for selected in itertools.islice(itertools.combinations(available, count), 128):
                candidates.append(
                    (
                        sum(d["free_memory_mb"] for d in selected),
                        order,
                        sid,
                        sorted(d["uuid"] for d in selected),
                    )
                )
        for _, _, sid, uuids in sorted(candidates):
            request_id = "proj-" + fingerprint([run_key, intent_key, sid, uuids])[:24]
            req = {
                k: intent[k]
                for k in (
                    "project_id",
                    "run_id",
                    "owner",
                    "peak_memory_mb",
                    "headroom_mb",
                    "expected_seconds",
                    "buffer_seconds",
                    "priority",
                    "authorization_ref",
                    "main_table_ref",
                )
            }
            req.update(
                request_id=request_id,
                resource_id=sid,
                device_uuids=uuids,
                allocation_intent=intent_key,
            )
            if shared:
                req.update(
                    sharing_mode="memory_budgeted",
                    sharing_authorization=intent["sharing_authorization"],
                )
                for key in ("colocation_scope", "colocation_peer_run_prefix"):
                    if key in intent:
                        req[key] = intent[key]
                if intent.get("credit_own_resident_memory"):
                    req["credit_own_resident_memory"] = True
            enqueue(req)
            try:
                acquire(request_id, intent["owner"])
            except (ValueError, KeyError, StopIteration):
                cancel(request_id, intent["owner"])
                continue
            with transaction(readonly=True) as db:
                claim = json.loads(
                    db.execute("SELECT record FROM claims WHERE id=?", (request_id,)).fetchone()[0]
                )
            return allocation_result(claim)
        return {
            "status": "waiting_no_verified_fit",
            "project_id": intent["project_id"],
            "run_id": intent["run_id"],
            "started": False,
            "launch_allowed": False,
        }


def allocation_result(claim, existing=False):
    directory = HOME / "allocations"
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    if directory.is_symlink():
        raise ValueError("Allocation directory cannot be a link")
    path = directory / (claim["claim_id"] + ".json")
    if path.is_symlink():
        raise ValueError("Allocation receipt cannot be a link")
    import experiment_sync
    import project_runtime

    experiment_sync.atomic_write(path, encoded(claim).encode())
    os.chmod(path, 0o600)
    return {
        "status": "existing_allocation_requires_reconciliation"
        if existing
        else "reserved_not_started",
        "claim_id": claim["claim_id"],
        "resource_id": claim["resource_id"],
        "allocation_file": str(path),
        "started": None if existing else False,
        "launch_allowed": False,
        "needs_begin_launch": not existing
        and project_runtime.project(claim["project_id"]) is not None,
    }


def snapshot(include_hardware=False):
    try:
        import resource_utilization

        efficiency = resource_utilization.snapshot()
        data = registry()
        observations, claims, queue = {}, [], []
        if (HOME / "coordination.sqlite").is_file():
            with transaction(readonly=True) as db:
                observations = {
                    sid: json.loads(body)
                    for sid, body in db.execute("SELECT resource,record FROM observations")
                }
                claims = [
                    {**json.loads(body), "state": state}
                    for body, state in db.execute(
                        "SELECT record,state FROM claims WHERE state!='released'"
                    )
                ]
                queue = [
                    json.loads(body)
                    for (body,) in db.execute("SELECT record FROM requests WHERE state='queued'")
                ]
        rows = []
        for entry in data["resources"]:
            sid = entry["resource_id"]
            obs = observations.get(sid)
            try:
                fresh(obs["observed_at"])
                state = (
                    "verified"
                    if obs.get("_resource_sha256") == fingerprint(entry)
                    else "unverified"
                )
            except (ValueError, TypeError):
                state = "stale" if obs else "unverified"
            visible_uuids = {d["uuid"] for d in obs["devices"]} if obs else set()
            assigned = [
                c
                for c in claims
                if c["resource_id"] == sid or visible_uuids & set(c["device_uuids"])
            ]
            if (
                entry["availability"] == "until"
                and timestamp(entry["available_until"]) <= time.time()
            ):
                state = "expired"
            if any(c["reserved_until"] <= time.time() for c in assigned):
                state = "overdue"
            rows.append(
                {
                    "resource_id": sid,
                    "label": entry.get("label", sid),
                    "declared_kind": entry.get("declared_kind", "unknown"),
                    "availability": entry["availability"],
                    "state": state,
                    "observed_at": obs.get("observed_at") if obs else None,
                    "device_count": len(obs["devices"]) if obs else None,
                    "active_claims": len(assigned),
                    **({"hardware": hardware_projection.project(obs)} if include_hardware else {}),
                    "efficiency": efficiency.get(
                        sid,
                        {
                            "state": "review_only",
                            "labels": ["利用情况待核验"],
                            "allocation_change_allowed": False,
                        },
                    ),
                }
            )
        # Default projection omits capacities; the protected dashboard may opt in.
        # Connection details, physical identities and source references remain private.
        result = {
            "schema_version": 1,
            "status": "ok",
            "resources": rows,
            "claims": [
                {
                    k: c[k]
                    for k in (
                        "claim_id",
                        "resource_id",
                        "project_id",
                        "run_id",
                        "state",
                        "reserved_until",
                    )
                }
                for c in claims
            ],
            "queue": [
                {
                    k: c[k]
                    for k in (
                        "request_id",
                        "resource_id",
                        "project_id",
                        "run_id",
                        "priority",
                    )
                }
                for c in sorted(queue, key=lambda c: c["priority"])
            ],
            "storage_pool_count": len(data.get("storage_pools", [])),
            "execution": {"ssh": False, "gpu_launch": False, "preemption": False},
        }
        result["revision"] = hashlib.sha256(encoded(result).encode()).hexdigest()
        return result
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error):
        return {
            "status": "unavailable",
            "resources": [],
            "claims": [],
            "queue": [],
            "revision": "unavailable",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    for name in ("observe", "enqueue", "reserve-idle"):
        sub.add_parser(name).add_argument("--file", required=True, type=Path)
    sub.choices["reserve-idle"].add_argument("--refresh", action="store_true")
    for name in ("acquire", "release", "mark-running", "cancel"):
        p = sub.add_parser(name)
        p.add_argument("--id", required=True)
        p.add_argument("--owner", required=True)
        if name not in {"acquire", "cancel"}:
            p.add_argument("--proof", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = (
            snapshot()
            if args.command == "status"
            else observe(load(args.file))
            if args.command == "observe"
            else enqueue(load(args.file))
            if args.command == "enqueue"
            else reserve_idle(load(args.file), args.refresh)
            if args.command == "reserve-idle"
            else cancel(args.id, args.owner)
            if args.command == "cancel"
            else acquire(args.id, args.owner)
            if args.command == "acquire"
            else finish(args.id, args.owner, load(args.proof), args.command == "mark-running")
        )
    except (OSError, ValueError, TypeError, KeyError, StopIteration, sqlite3.Error):
        parser.exit(2, "Resource coordination rejected; inspect private inputs locally.\n")
    print(encoded(result))


if __name__ == "__main__":
    main()
