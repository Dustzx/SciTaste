"""Local experiment-to-report receipts. Never executes research or accesses SSH.

Original project files remain authoritative. This module maintains a bounded,
rebuildable presentation index of explicit receipts and source-change notices.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import hashlib
import json
import math
import os
import re
import sqlite3
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = Path(os.environ.get("SCITASTE_REPORT_ROOT", str(ROOT.parent / "report")))
REGISTRY = Path(
    os.environ.get("SCITASTE_SYNC_REGISTRY", str(REPORT / "PROJECT_INTEGRATIONS.json"))
)
DATABASE = Path(
    os.environ.get("SCITASTE_SYNC_DATABASE", str(ROOT / "cache/experiment-sync.sqlite"))
)
LIMIT = 256 * 1024
MAX_RECEIPTS = 2000
IDENTITY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
BLOCKED = {
    "calls.jsonl",
    "API_LEDGER.json",
    "API_AUTHORIZATION.json",
    "PREDICTIONS.json",
}


def now():
    return dt.datetime.now(dt.UTC).isoformat(timespec="microseconds")


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def digest(body):
    return hashlib.sha256(body).hexdigest()


def mapping(value):
    if not isinstance(value, dict):
        raise ValueError("Expected a structured object")  # noqa: TRY004 - uniform receipt validation
    return value


def binding(project):
    return digest(
        encoded(
            [
                str(Path(project["source_root"]).resolve()),
                str(Path(project["integration_dir"]).resolve()),
            ]
        ).encode()
    )


def atomic_write(path, body):
    descriptor, temporary = tempfile.mkstemp(prefix=".sync-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def persist_receipt(project, receipt):
    folder = Path(project["integration_dir"]) / "progress/events"
    if Path(project["source_root"]).resolve() not in folder.resolve().parents:
        raise ValueError("Receipt directory escapes project")
    folder.mkdir(parents=True, exist_ok=True)
    body = encoded(receipt).encode()
    path = folder / (receipt["event_id"] + "-" + digest(body)[:16] + ".json")
    if path.is_symlink():
        raise ValueError("Receipt cannot be a link")
    if not path.exists():
        if sum(1 for _ in folder.glob("*.json")) >= MAX_RECEIPTS:
            raise ValueError(
                "Receipt capacity exceeded; preserve history and archive explicitly"
            )
        atomic_write(path, body)
    return path


def small_json(path, limit=LIMIT):
    path = Path(path)
    if path.stat().st_size > limit:
        raise ValueError("Presentation file exceeds byte bound")
    body = path.read_bytes()
    if len(body) > limit:
        raise ValueError("Presentation file exceeds byte bound")
    return json.loads(body)


def projects():
    if not REGISTRY.is_file():
        return []
    registry = mapping(small_json(REGISTRY))
    rows = registry.get("projects", [])
    if (
        registry.get("schema_version") != 1
        or not isinstance(rows, list)
        or len(rows) > 100
    ):
        raise ValueError("Invalid local integration registry")
    seen = set()
    for row in rows:
        mapping(row)
        sid = row.get("project_id", "")
        if not IDENTITY.fullmatch(sid) or sid in seen:
            raise ValueError("Invalid integration identity")
        seen.add(sid)
        root = Path(row["source_root"]).resolve()
        integration = Path(row["integration_dir"]).resolve()
        if root not in integration.parents:
            raise ValueError("Integration directory escapes project")
    return rows


def source(project, reference):
    mapping(reference)
    root = Path(project["source_root"]).resolve()
    path = (root / reference["path"]).resolve()
    if (
        root not in path.parents
        or path.name in BLOCKED
        or path.suffix not in {".md", ".json"}
        or path.name.startswith(".env")
        or any(
            token in path.name.lower()
            for token in (
                "sealed",
                "label",
                "prediction",
                "credential",
                "secret",
                "tokenizer",
            )
        )
        or not path.is_file()
        or path.stat().st_size > LIMIT
    ):
        raise ValueError("Source is outside bounded project summaries")
    body = path.read_bytes()
    if len(body) > LIMIT:
        raise ValueError("Source exceeds byte bound")
    return path, body, digest(body) == reference.get("sha256")


def pointer(value, locator):
    if not isinstance(locator, str) or not locator.startswith("/"):
        raise ValueError("Measurement needs a JSON pointer")
    for part in locator[1:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def text(value, maximum=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError("Missing or oversized presentation text")
    return value


def validate(project, receipt):
    mapping(receipt)
    if (
        receipt.get("schema_version") != 1
        or receipt.get("project_id") != project["project_id"]
    ):
        raise ValueError("Receipt identity mismatch")
    for key in ("event_id", "run_id"):
        if not IDENTITY.fullmatch(receipt.get(key, "")):
            raise ValueError("Invalid receipt identity")
    kind, status = receipt.get("kind"), receipt.get("status")
    revision = receipt.get("receipt_revision", 1)
    if type(revision) is not int or not 1 <= revision <= 100000:
        raise ValueError("Receipt revision must be a positive integer")
    if kind not in {"main_result", "diagnostic", "engineering", "unmapped"}:
        raise ValueError("Unknown evidence role")
    if status not in {"completed", "failed", "cancelled"}:
        raise ValueError("Only terminal records are synchronized")
    refs = receipt.get("evidence", [])
    if not isinstance(refs, list) or not 1 <= len(refs) <= 12:
        raise ValueError("Explicit evidence required")
    files, valid, evidence = [], True, []
    for ref in refs:
        path, body, matches = source(project, ref)
        valid = valid and matches
        files.append((path, body))
        evidence.append({"name": path.name, "sha256": digest(body), "matches": matches})
    review = mapping(receipt.get("review", {}))
    if review.get("status", "pending") not in {"pending", "accepted"}:
        raise ValueError("Unknown source review state")
    accepted = review.get("status") == "accepted"
    if accepted:
        text(review.get("reviewer"), 240)
        text(review.get("reviewed_at"), 80)
    table = receipt.get("main_table")
    if kind == "main_result" and not table:
        raise ValueError("Main result requires a table binding")
    table_view = None
    if table:
        mapping(table)
        text(table.get("id"), 128)
        text(table.get("version"), 128)
        path, body, matches = source(project, table["source"])
        valid = valid and matches
        table_view = {
            "id": table["id"],
            "version": table["version"],
            "source_name": path.name,
            "matches": matches,
        }
    measurements = receipt.get("measurements", [])
    if not isinstance(measurements, list) or len(measurements) > 32:
        raise ValueError("Too many presentation measurements")
    if kind == "main_result" and not measurements:
        raise ValueError("Main result requires source-bound measured values")
    values = []
    for item in measurements:
        mapping(item)
        index = item.get("evidence_index")
        if type(index) is not int or not 0 <= index < len(files):
            raise ValueError("Measurement lacks indexed evidence")
        path, body = files[index]
        if path.suffix != ".json":
            raise ValueError("Numeric projection requires structured evidence")
        try:
            measured = pointer(json.loads(body), item.get("pointer"))
        except (ValueError, KeyError, TypeError, IndexError):
            if not valid:
                continue
            raise
        if (
            type(measured) not in (int, float)
            or not math.isfinite(measured)
            or type(item.get("value")) not in (int, float)
            or (valid and measured != item["value"])
        ):
            raise ValueError("Measurement does not match its source")
        values.append(
            {key: text(item.get(key), 240) for key in ("method", "task", "metric")}
            | {"value": measured, "unit": item.get("unit", "")}
        )
    finding = text(receipt.get("finding"))
    claim_impact = text(receipt.get("claim_impact"))
    next_action = mapping(receipt.get("next_action", {}))
    if next_action.get("state") not in {
        "proposed",
        "approved",
        "queued",
        "running",
        "none",
    }:
        raise ValueError("Next action needs an explicit execution identity")
    text(next_action.get("description"))
    claims = receipt.get("claim_ids", [])
    if (
        not isinstance(claims, list)
        or len(claims) > 16
        or any(not isinstance(c, str) for c in claims)
    ):
        raise ValueError("Invalid claim mapping")
    state = (
        "stale"
        if not valid
        else "failed"
        if status != "completed"
        else "awaiting_review"
        if not accepted
        else "main_ready"
        if kind == "main_result"
        else "engineering_ready"
        if kind == "engineering"
        else "clue_ready"
        if claims or table
        else "awaiting_mapping"
    )
    return {
        "_binding": binding(project),
        "project_id": project["project_id"],
        "report_id": project.get("report_id"),
        "event_id": receipt["event_id"],
        "run_id": receipt["run_id"],
        "kind": kind,
        "receipt_revision": revision,
        "status": status,
        "sync_state": state,
        "finding": finding,
        "claim_impact": claim_impact,
        "claim_ids": claims,
        "next_action": next_action,
        "main_table": table_view,
        "measurements": values,
        "evidence": evidence,
        "source_review": review.get("status", "pending"),
        "reviewer": review.get("reviewer") if accepted else None,
        "occurred_at": receipt.get("occurred_at"),
        "scope": "来源声明与引用核验；不等同独立复现、科学门通过或自动修改论文事实",
    }


def connect():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS events (
          project TEXT, event TEXT, version TEXT, record TEXT, seen TEXT, revision INTEGER,
          UNIQUE(project,event,version));
        CREATE TABLE IF NOT EXISTS observations (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS health (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS current_events (
          project TEXT, event TEXT, version TEXT, revision INTEGER, updated TEXT,
          PRIMARY KEY(project,event));
    """)
    return db


def store(db, record):
    body = encoded(record)
    db.execute(
        "INSERT OR IGNORE INTO events VALUES(?,?,?,?,?,?)",
        (
            record["project_id"],
            record["event_id"],
            digest(body.encode()),
            body,
            now(),
            record.get("receipt_revision", 1),
        ),
    )
    version = digest(body.encode())
    revision = record.get("receipt_revision", 1)
    current = db.execute(
        "SELECT version,revision FROM current_events WHERE project=? AND event=?",
        (record["project_id"], record["event_id"]),
    ).fetchone()
    if current is None or (revision >= current[1] and current[0] != version):
        db.execute(
            "INSERT OR REPLACE INTO current_events VALUES(?,?,?,?,?)",
            (record["project_id"], record["event_id"], version, revision, now()),
        )


def observe(db, key, fingerprint):
    old = db.execute("SELECT value FROM observations WHERE key=?", (key,)).fetchone()
    db.execute("INSERT OR REPLACE INTO observations VALUES(?,?)", (key, fingerprint))
    return old is not None and old[0] != fingerprint


def terminal_notices(db, project, folder, errors):
    config = folder / "watch.json"
    if not config.is_file():
        return
    if config.is_symlink():
        raise ValueError("Watch configuration must be an owned local file")
    watches = mapping(small_json(config)).get("watches", [])
    if not isinstance(watches, list) or len(watches) > 64:
        raise ValueError("Invalid bounded watch list")
    for watch in watches:
        db.execute("SAVEPOINT watch_entry")
        try:
            terminal_notice(db, project, watch)
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            db.execute("ROLLBACK TO watch_entry")
            errors.append(
                {
                    "project_id": project["project_id"],
                    "scope": "watch",
                    "error": type(exc).__name__,
                }
            )
        finally:
            db.execute("RELEASE watch_entry")


def terminal_notice(db, project, watch):
    mapping(watch)
    root = Path(project["source_root"]).resolve()
    path = (root / watch["path"]).resolve()
    ref = {"path": str(path), "sha256": ""}
    path, body, _ = source(project, ref)
    value = pointer(json.loads(body), watch.get("pointer", "/status"))
    identity = digest(
        encoded([watch["run_id"], str(path), watch.get("pointer", "/status")]).encode()
    )[:16]
    changed = observe(db, project["project_id"] + ":watch:" + identity, encoded(value))
    if not changed or value not in watch.get(
        "terminal_values", ["completed", "failed", "cancelled"]
    ):
        return
    receipt = {
        "schema_version": 1,
        "project_id": project["project_id"],
        "event_id": "watch-" + identity,
        "receipt_revision": db.execute(
            "SELECT COALESCE(MAX(revision),0)+1 FROM events WHERE project=? AND event=?",
            (project["project_id"], "watch-" + identity),
        ).fetchone()[0],
        "run_id": watch["run_id"],
        "kind": "unmapped",
        "status": "cancelled"
        if value in {"cancelled", "stopped"}
        else "failed"
        if value == "failed"
        else "completed",
        "finding": "已发现本地终态记录，等待评分/主表映射与来源验收。",
        "claim_impact": "任务终态尚不能说明方法效果。",
        "next_action": {
            "state": "proposed",
            "description": "执行助手验收证据并提交完整主表/线索收据。",
        },
        "evidence": [{"path": str(path), "sha256": digest(body)}],
    }
    persist_receipt(project, receipt)
    store(db, validate(project, receipt))


def scan_once():
    errors, imported = [], 0
    rows = projects()
    index = {}
    try:
        if (REPORT / "sources.json").is_file():
            index = mapping(small_json(REPORT / "sources.json", 4 * 1024 * 1024))
    except (OSError, ValueError, TypeError) as exc:
        errors.append({"scope": "sources", "error": type(exc).__name__})
    with connect() as db:
        for project in rows:
            pid = project["project_id"]
            folder = Path(project["integration_dir"]) / "progress"
            root = Path(project["source_root"]).resolve()
            if root not in folder.resolve().parents:
                errors.append(
                    {"project_id": pid, "scope": "integration", "error": "UnsafePath"}
                )
                continue
            try:
                terminal_notices(db, project, folder, errors)
            except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                errors.append(
                    {"project_id": pid, "scope": "watch", "error": type(exc).__name__}
                )
            paths = sorted((folder / "events").glob("*.json"))
            if len(paths) > MAX_RECEIPTS:
                errors.append(
                    {
                        "project_id": pid,
                        "scope": "capacity",
                        "error": "ReceiptCapacityExceeded",
                    }
                )
                continue
            for path in paths:
                receipt = None
                try:
                    if path.is_symlink() or root not in path.resolve().parents:
                        raise ValueError("Receipt links are not accepted")
                    receipt = small_json(path)
                    store(db, validate(project, receipt))
                    imported += 1
                except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                    if isinstance(receipt, dict) and receipt.get("project_id") == pid:
                        old = db.execute(
                            "SELECT record FROM events WHERE project=? AND event=? AND revision=? ORDER BY rowid DESC LIMIT 1",
                            (
                                pid,
                                receipt.get("event_id"),
                                receipt.get("receipt_revision", 1),
                            ),
                        ).fetchone()
                        if old:
                            prior = json.loads(old[0])
                            prior["sync_state"] = "stale"
                            prior["measurements"] = []
                            store(db, prior)
                    errors.append(
                        {
                            "project_id": pid,
                            "scope": "receipt"
                            if isinstance(receipt, dict)
                            and receipt.get("project_id") == pid
                            and isinstance(receipt.get("event_id"), str)
                            else "receipt_unreadable",
                            "file": path.name,
                            "error": type(exc).__name__,
                        }
                    )
            try:
                indexed = mapping(
                    mapping(index.get("projects", {})).get(project.get("report_id"), {})
                )
                indexed_sources = mapping(indexed.get("sources", {}))
            except (ValueError, TypeError) as exc:
                errors.append(
                    {"project_id": pid, "scope": "sources", "error": type(exc).__name__}
                )
                indexed_sources = {}
            for role, reference in indexed_sources.items():
                if role not in {"status", "results", "plan"}:
                    continue
                try:
                    path, body, _ = source(project, reference)
                    if observe(db, pid + ":source:" + role, digest(body)):
                        store(
                            db,
                            {
                                "_binding": binding(project),
                                "project_id": pid,
                                "report_id": project.get("report_id"),
                                "event_id": "source-" + role,
                                "run_id": "source-change",
                                "kind": "unmapped",
                                "sync_state": "source_changed",
                                "finding": "权威"
                                + role
                                + "记录已变更；尚未生成主表/线索验收收据。",
                                "claim_impact": "仅确认来源变化，不推定新分数或方法收益。",
                                "next_action": {
                                    "state": "proposed",
                                    "description": "读取源变更，验收后绑定主表或关键线索。",
                                },
                                "measurements": [],
                                "main_table": None,
                                "evidence": [
                                    {"name": path.name, "sha256": digest(body)}
                                ],
                            },
                        )
                except (OSError, ValueError, KeyError, TypeError):
                    pass  # Missing or cross-project references never broaden the read boundary.
        health = {
            "last_scan_at": now(),
            "registered_projects": len(rows),
            "receipt_files_checked": imported,
            "errors": errors[:100],
        }
        db.execute(
            "INSERT OR REPLACE INTO health VALUES('observer',?)", (encoded(health),)
        )
    return health


def snapshot():
    if not DATABASE.is_file():
        return {
            "schema_version": 1,
            "projects": [],
            "events": [],
            "observer": {},
            "revision": "empty",
        }
    try:
        registered = projects()
        with sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True, timeout=10) as db:
            health = db.execute(
                "SELECT value FROM health WHERE key='observer'"
            ).fetchone()
            events = db.execute("""SELECT e.record,c.updated FROM current_events c JOIN events e
                ON e.project=c.project AND e.event=c.event AND e.version=c.version
                ORDER BY c.updated DESC""").fetchall()
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error):
        return {
            "schema_version": 1,
            "projects": [],
            "events": [],
            "observer": {
                "status": "unavailable",
                "errors": [{"error": "IndexUnavailable"}],
            },
            "revision": "unavailable",
        }
    observer = json.loads(health[0]) if health else {}
    bindings = {p["project_id"]: binding(p) for p in registered}
    observer["registered_projects"] = len(registered)
    observer["errors"] = [
        item
        for item in observer.get("errors", [])
        if not item.get("project_id") or item["project_id"] in bindings
    ]
    records = [{**json.loads(body), "synced_at": seen} for body, seen in events]
    records = [
        record
        for record in records
        if record.get("_binding") == bindings.get(record["project_id"])
    ]
    for record in records:
        record.pop("_binding", None)
    overflow = {
        e.get("project_id")
        for e in observer.get("errors", [])
        if e.get("scope") in {"capacity", "receipt_unreadable"}
    }
    for record in records:
        if record["project_id"] in overflow or observer.get("last_error"):
            record["sync_state"] = "unavailable"
            record["measurements"] = []
    reviewed_runs = {
        (r["project_id"], r["run_id"])
        for r in records
        if r["sync_state"] in {"main_ready", "clue_ready"}
    }
    records = [
        r
        for r in records
        if not (
            r["event_id"].startswith("watch-")
            and r.get("status") == "completed"
            and r["sync_state"] == "awaiting_review"
            and (r["project_id"], r["run_id"]) in reviewed_runs
        )
    ]  # Durable notifications remain in the outbox/history; reviewed evidence takes display precedence.
    records = records[:500]
    groups = []
    for project in registered:
        items = [r for r in records if r["project_id"] == project["project_id"]]
        groups.append(
            {
                "project_id": project["project_id"],
                "report_id": project.get("report_id"),
                "counts": {
                    state: sum(r["sync_state"] == state for r in items)
                    for state in (
                        "main_ready",
                        "clue_ready",
                        "engineering_ready",
                        "awaiting_mapping",
                        "awaiting_review",
                        "stale",
                        "failed",
                        "source_changed",
                        "unavailable",
                    )
                },
                "latest": next(
                    (r for r in items if r.get("kind") != "engineering"),
                    items[0] if items else None,
                ),
            }
        )
    return {
        "schema_version": 1,
        "projects": groups,
        "events": records,
        "observer": observer,
        "revision": digest(
            encoded(
                [groups, records, observer.get("errors"), observer.get("last_error")]
            ).encode()
        ),
        "policy": "本地收据自动投影；不启动模型、SSH或研究任务，不覆盖源结果。",
    }


def watch(stop, interval=20):
    while not stop.is_set():
        try:
            scan_once()
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            sqlite3.Error,
        ) as exc:
            print("Experiment sync observer:", type(exc).__name__, flush=True)
            try:
                with connect() as db:
                    db.execute(
                        "INSERT OR REPLACE INTO health VALUES('observer',?)",
                        (
                            encoded(
                                {
                                    "last_error": type(exc).__name__,
                                    "errors": [{"error": "ObserverUnavailable"}],
                                }
                            ),
                        ),
                    )
            except (OSError, sqlite3.Error):
                pass
        stop.wait(interval)


def record(project_id, receipt_path):
    project = next((p for p in projects() if p["project_id"] == project_id), None)
    if project is None:
        raise ValueError("Project is not registered for local synchronization")
    receipt = small_json(receipt_path)
    validate(project, receipt)
    path = persist_receipt(project, receipt)
    scan_once()
    return {"status": "recorded", "event_id": receipt["event_id"], "path": str(path)}


def watch_run(project_id, run_id, status_path, locator="/status"):
    project = next((p for p in projects() if p["project_id"] == project_id), None)
    if project is None or not IDENTITY.fullmatch(run_id):
        raise ValueError("Registered project and valid run identity required")
    path, body, _ = source(project, {"path": status_path, "sha256": ""})
    pointer(json.loads(body), locator)
    folder = Path(project["integration_dir"]) / "progress"
    if Path(project["source_root"]).resolve() not in folder.resolve().parents:
        raise ValueError("Watch directory escapes project")
    folder.mkdir(parents=True, exist_ok=True)
    config = folder / "watch.json"
    if config.is_symlink():
        raise ValueError("Watch configuration cannot be a link")
    descriptor = os.open(
        folder / "watch.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600
    )
    with os.fdopen(descriptor, "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = (
            mapping(small_json(config))
            if config.is_file()
            else {"schema_version": 1, "watches": []}
        )
        data["watches"] = [row for row in data["watches"] if row["path"] != str(path)]
        data["watches"].append(
            {
                "run_id": run_id,
                "path": str(path),
                "pointer": locator,
                "terminal_values": [
                    "completed",
                    "complete",
                    "completed_scored",
                    "failed",
                    "cancelled",
                    "stopped",
                ],
            }
        )
        atomic_write(config, encoded(data).encode())
    scan_once()  # Establish a baseline; never label pre-existing history as a fresh completion.
    return {"status": "watch_registered", "project_id": project_id, "run_id": run_id}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("scan")
    commands.add_parser("status")
    commands.add_parser("watch")
    submit = commands.add_parser("record")
    submit.add_argument("--project", required=True)
    submit.add_argument("--receipt", required=True, type=Path)
    register = commands.add_parser("watch-run")
    register.add_argument("--project", required=True)
    register.add_argument("--run", required=True)
    register.add_argument("--status", required=True)
    register.add_argument("--pointer", default="/status")
    args = parser.parse_args()
    if args.command == "watch":
        watch(threading.Event())
    else:
        value = (
            watch_run(args.project, args.run, args.status, args.pointer)
            if args.command == "watch-run"
            else record(args.project, args.receipt)
            if args.command == "record"
            else scan_once()
            if args.command == "scan"
            else snapshot()
        )
        print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
