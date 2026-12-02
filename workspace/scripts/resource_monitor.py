"""Bounded, read-only observation worker for the installation's fixed registry."""

from __future__ import annotations

import fcntl
import os
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import gpu_probe
import resource_coordinator as rc

INTERVAL = 60
_LOCK = threading.Lock()


def read():
    path = rc.HOME / "monitor.json"
    if not path.exists():
        return {"enabled": False, "phase": "idle", "resources": []}
    return rc.load(path)


def write(value):
    rc.HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    if rc.HOME.is_symlink():
        raise ValueError("Unsafe monitor directory")
    fd, name = tempfile.mkstemp(dir=rc.HOME, prefix=".monitor-")
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(rc.encoded(value))
        os.replace(name, rc.HOME / "monitor.json")
    finally:
        if os.path.exists(name):
            os.unlink(name)


def snapshot():
    with _LOCK:
        state = read()
    # Never project subprocess errors, connection records or device measurements.
    return {
        **{k: state.get(k) for k in ("enabled", "phase", "started_at", "finished_at")},
        "interval_seconds": INTERVAL,
        "resources": state.get("resources", []),
    }


def configure(enabled):
    if type(enabled) is not bool:
        raise ValueError("Expected boolean monitoring setting")
    with _LOCK:
        state = read()
        write({**state, "enabled": enabled})
    if enabled:
        trigger()
    return snapshot()


def collect(entry):
    sid = entry["resource_id"]
    if (
        entry["availability"] == "until"
        and rc.timestamp(entry["available_until"]) <= time.time()
    ):
        return {"resource_id": sid, "outcome": "skipped_expired"}
    try:
        # Existing sensor enforces pinned host keys, credential helper SHA and inventory.
        rc.observe(gpu_probe.probe(entry))
        return {"resource_id": sid, "outcome": "observed"}
    except Exception:  # noqa: BLE001 - isolate sensor failures without leaking private errors
        # Full remote errors can contain addresses or credential-source paths.
        return {"resource_id": sid, "outcome": "failed"}


def run(fd, entries):
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(collect, entries))
        with _LOCK:
            state = read()
            write(
                {
                    **state,
                    "phase": "completed",
                    "finished_at": time.time(),
                    "resources": results,
                }
            )
    except Exception:  # noqa: BLE001 - isolate sensor failures without leaking private errors
        with _LOCK:
            state = read()
            write({**state, "phase": "failed", "finished_at": time.time()})
    finally:
        os.close(fd)


def trigger():
    with _LOCK:
        rc.HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
        if rc.HOME.is_symlink():
            raise ValueError("Unsafe monitor directory")
        fd = os.open(
            rc.HOME / "monitor.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600
        )
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            return {"accepted": False, "reason": "in_progress"}
        try:
            state = read()
            if time.time() - state.get("started_at", 0) < INTERVAL:
                os.close(fd)
                return {"accepted": False, "reason": "cooldown"}
            entries = rc.registry()["resources"]
            write(
                {
                    **state,
                    "phase": "querying",
                    "started_at": time.time(),
                    "resources": [],
                }
            )
            threading.Thread(target=run, args=(fd, entries), daemon=True).start()
        except Exception:
            os.close(fd)
            raise
    return {"accepted": True, "reason": "started"}


def watch(stop):
    while not stop.wait(5):
        try:
            state = read()
            if state.get("enabled", False):
                trigger()
        except (OSError, ValueError, KeyError):
            pass
