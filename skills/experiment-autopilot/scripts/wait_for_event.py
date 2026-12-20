#!/usr/bin/env python3
"""Read-only, debounced event wait. Return to an active tool caller; no model API."""

import argparse
import fcntl
import hashlib
import json
import math
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path

DIMENSIONS = {"failure", "resource_risk", "decision_required", "project_risk"}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic(path, value):
    path = Path(path)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix="." + path.name)
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(value, f, ensure_ascii=False, allow_nan=False)
            f.write("\n")
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def validate_contract(c):
    assert c["schema_version"] == 1 and isinstance(c["run_id"], str) and c["run_id"]
    assert isinstance(c["adapter_argv"], list) and c["adapter_argv"]
    assert all(isinstance(x, str) and x for x in c["adapter_argv"])
    for key in (
        "poll_seconds",
        "probe_timeout_seconds",
        "source_max_age_seconds",
        "confirm_seconds",
        "observation_failure_seconds",
    ):
        assert number(c[key]) and c[key] > 0, key
    assert c["poll_seconds"] >= 1
    assert type(c["confirmations"]) is int and c["confirmations"] >= 2
    assert isinstance(c["phase_rules"], dict) and c["phase_rules"]
    for rule in c["phase_rules"].values():
        assert isinstance(rule, dict)
        if "stall_seconds" in rule:
            assert number(rule["stall_seconds"]) and rule["stall_seconds"] > 0
        if "source_max_age_seconds" in rule:
            assert number(rule["source_max_age_seconds"]) and rule["source_max_age_seconds"] > 0
    assert isinstance(c["pins"], dict) and c["pins"]
    # Pin executable scripts, not the system interpreter binary.
    assert any(x in c["pins"] for x in c["adapter_argv"])
    for path, sha in c["pins"].items():
        assert Path(path).is_absolute() and len(sha) == 64
    assert isinstance(c.get("immediate_codes", []), list)


class Engine:
    def __init__(self, contract, saved=None):
        self.c = contract
        self.s = saved or {"conditions": {}, "history": []}

    def step(self, snap, now, tick, error=None):
        """tick is a local monotonic clock. Count independent observations, not rereads."""
        c, s = self.c, self.s
        active = {}
        phase = snap.get("phase") if isinstance(snap, dict) else None

        def add(key, evidence, immediate=False, token=None):
            active[key] = (evidence, immediate, token)

        valid = False
        fresh = False
        if error:
            add("observation_unavailable", {"cause": error}, token=str(tick))
        else:
            try:
                assert snap["schema_version"] == 1
                assert isinstance(snap["run_id"], str)
                if snap["run_id"] != c["run_id"]:
                    add("identity_changed", {"field": "run_id"}, True)
                else:
                    assert isinstance(snap["observation_id"], str) and snap["observation_id"]
                    assert number(snap["observed_at"])
                    rule = c["phase_rules"].get(phase)
                    assert rule is not None, "unregistered phase"
                    age = now - snap["observed_at"]
                    limit = rule.get("source_max_age_seconds", c["source_max_age_seconds"])
                    if age < -60 or age > limit:
                        add(
                            "observation_unavailable",
                            {"cause": "source_stale_or_clock", "age_seconds": round(age, 3)},
                            token=str(tick),
                        )
                    else:
                        self.validate_snapshot(snap)
                        previous = s.get("last")
                        if previous:
                            if snap["observation_id"] == previous["observation_id"]:
                                assert snap["observed_at"] == previous["observed_at"]
                            else:
                                assert snap["observed_at"] > previous["observed_at"]
                        valid = True
            except (AssertionError, KeyError, TypeError, ValueError):
                add("observation_unavailable", {"cause": "invalid_snapshot"}, token=str(tick))
        if valid:
            obs = snap["observation_id"]
            rule = c["phase_rules"][phase]
            # Freshness alone is not an independent progress sample.
            previous = s.get("last")
            fresh = previous is None or (
                obs != previous["observation_id"] and snap["observed_at"] > previous["observed_at"]
            )
            if fresh:
                if (
                    previous
                    and phase == previous["phase"]
                    and snap["progress"] < previous["progress"]
                ):
                    add(
                        "progress_regressed",
                        {"before": previous["progress"], "after": snap["progress"]},
                        True,
                    )
                changed = (
                    previous is None
                    or phase != previous["phase"]
                    or snap["progress"] > previous["progress"]
                )
                if changed:
                    s["last_advance_tick"] = tick
                s["last"] = {
                    k: snap[k]
                    for k in ("phase", "observation_id", "observed_at", "progress", "target")
                }
            if snap.get("completed", False):
                if all(
                    snap.get(k) is True
                    for k in ("coverage_complete", "outputs_complete", "owned_exited")
                ):
                    add("completed", {"progress": snap["progress"], "target": snap["target"]}, True)
                else:
                    add(
                        "terminal_incomplete",
                        {"progress": snap["progress"], "target": snap["target"]},
                        token=obs,
                    )
            elif (
                rule.get("stall_seconds")
                and tick - s.get("last_advance_tick", tick) >= rule["stall_seconds"]
            ):
                add(
                    "stalled",
                    {
                        "progress": snap["progress"],
                        "phase": phase,
                        "unchanged_seconds": round(tick - s["last_advance_tick"], 3),
                    },
                    token=obs,
                )
            for sig in snap.get("signals", []):
                key = sig["dimension"] + ":" + sig["code"]
                add(key, sig.get("evidence", {}), sig["code"] in c.get("immediate_codes", []), obs)
        ready = []
        conditions = s["conditions"]
        for key, (evidence, immediate, token) in active.items():
            v = conditions.setdefault(key, {"count": 0, "first_tick": tick, "emitted": False})
            if token is None or token != v.get("last_token"):
                v["count"] += 1
                v["last_token"] = token
            duration = tick - v["first_tick"]
            required = (
                c["observation_failure_seconds"]
                if key == "observation_unavailable"
                else c["confirm_seconds"]
            )
            confirmed = immediate or (v["count"] >= c["confirmations"] and duration >= required)
            if confirmed and not v["emitted"]:
                ready.append({"reason": key, "evidence": evidence})
                v["emitted"] = True
        # Unknown data cannot clear a previously latched failure. A known fresh
        # healthy observation rearms only conditions actually absent there.
        if valid and fresh:
            for key in list(conditions):
                if key not in active:
                    del conditions[key]
        elif valid:
            # A successful read of still-fresh evidence resolves a transient
            # reader failure, even when the producer has not published again.
            conditions.pop("observation_unavailable", None)
        if ready:
            event = {"run_id": c["run_id"], "phase": phase, "at": now, "events": ready[:8]}
            s["history"] = ([*s.get("history", []), event])[-20:]
            return event
        return None

    def validate_snapshot(self, snap):
        for k in ("progress", "target"):
            assert type(snap[k]) is int and snap[k] >= 0
        assert snap["progress"] <= snap["target"]
        for key in ("completed", "coverage_complete", "outputs_complete", "owned_exited"):
            assert key not in snap or type(snap[key]) is bool
        if snap.get("coverage_complete"):
            assert snap["progress"] == snap["target"]
        signals = snap.get("signals", [])
        assert isinstance(signals, list) and len(signals) <= 16
        keys = set()
        for sig in signals:
            assert sig["dimension"] in DIMENSIONS
            assert isinstance(sig["code"], str) and 0 < len(sig["code"]) <= 80
            key = (sig["dimension"], sig["code"])
            assert key not in keys
            keys.add(key)
            assert isinstance(sig.get("evidence", {}), dict)
        assert len(json.dumps(snap, allow_nan=False).encode()) <= 65536


def probe(c):
    with tempfile.TemporaryFile() as out:
        r = subprocess.run(
            c["adapter_argv"],
            stdout=out,
            stderr=subprocess.DEVNULL,
            timeout=c["probe_timeout_seconds"],
            check=False,
        )
        assert r.returncode == 0, "adapter_failed"
        assert out.tell() <= 65536, "adapter_output_too_large"
        out.seek(0)
        return json.load(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--contract", type=Path, required=True)
    p.add_argument("--state", type=Path, required=True)
    p.add_argument("--seconds", type=float, required=True)
    p.add_argument(
        "--check",
        action="store_true",
        help="Validate pins and one read-only adapter sample; do not wait",
    )
    a = p.parse_args()
    assert number(a.seconds) and a.seconds > 0
    c = json.loads(a.contract.read_text())
    validate_contract(c)
    contract_sha = digest(a.contract)

    def pins_ok():
        return digest(a.contract) == contract_sha and all(
            digest(k) == v for k, v in c["pins"].items()
        )

    assert pins_ok(), "source pins changed"
    if a.check:
        snap = probe(c)
        e = Engine(c)
        e.validate_snapshot(snap)
        assert snap["run_id"] == c["run_id"] and snap["phase"] in c["phase_rules"]
        assert isinstance(snap["observation_id"], str) and number(snap["observed_at"])
        print(
            json.dumps(
                {
                    "check": "passed",
                    "run_id": c["run_id"],
                    "phase": snap["phase"],
                    "source_age_seconds": round(time.time() - snap["observed_at"], 3),
                    "health_accepted": False,
                    "waiting_started": False,
                }
            )
        )
        return
    a.state.parent.mkdir(parents=True, exist_ok=True)
    with a.state.with_suffix(a.state.suffix + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        boot_path = Path("/proc/sys/kernel/random/boot_id")
        boot = boot_path.read_text().strip() if boot_path.exists() else None
        saved = json.loads(a.state.read_text()) if a.state.exists() else {}
        if saved:
            assert saved["contract_sha256"] == contract_sha, "use a new state for a new contract"
        engine_saved = saved.get("engine") if boot and saved.get("boot_id") == boot else None
        e = Engine(c, engine_saved)
        started = time.monotonic()
        cancelled = []

        def stop(signum, frame):
            cancelled.append(signum)

        old = {s: signal.signal(s, stop) for s in (signal.SIGTERM, signal.SIGINT)}
        try:
            while True:
                tick = time.monotonic()
                now = time.time()
                event = None
                if cancelled:
                    event = {"run_id": c["run_id"], "at": now, "events": [{"reason": "cancelled"}]}
                else:
                    try:
                        unchanged = pins_ok()
                    except OSError:
                        unchanged = False
                    if not unchanged:
                        event = {
                            "run_id": c["run_id"],
                            "at": now,
                            "events": [{"reason": "contract_changed"}],
                        }
                    elif tick - started >= a.seconds:
                        event = {
                            "run_id": c["run_id"],
                            "at": now,
                            "events": [{"reason": "check_deadline"}],
                        }
                    else:
                        try:
                            snap = probe(c)
                            event = e.step(snap, time.time(), time.monotonic())
                        except (
                            OSError,
                            ValueError,
                            KeyError,
                            TypeError,
                            AssertionError,
                            subprocess.SubprocessError,
                        ) as exc:
                            event = e.step(None, time.time(), time.monotonic(), type(exc).__name__)
                state = {
                    "schema_version": 1,
                    "run_id": c["run_id"],
                    "contract_sha256": contract_sha,
                    "boot_id": boot,
                    "pid": os.getpid(),
                    "status": "returned" if event else "waiting",
                    "elapsed_seconds": time.monotonic() - started,
                    "engine": e.s,
                    "model_calls": 0,
                    "event": event,
                }
                atomic(a.state, state)
                if event:
                    print(
                        json.dumps({**event, "state_path": str(a.state)}, ensure_ascii=False),
                        flush=True,
                    )
                    return
                time.sleep(min(c["poll_seconds"], max(0, a.seconds - (time.monotonic() - started))))
        finally:
            for sig, handler in old.items():
                signal.signal(sig, handler)


if __name__ == "__main__":
    main()
