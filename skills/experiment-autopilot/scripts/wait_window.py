#!/usr/bin/env python3
"""A resumability record for a local wait; never polls or controls experiments."""

import argparse
import json
import math
import os
import signal
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def run(seconds, state):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("seconds must be finite and positive")
    state = Path(state)
    state.parent.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    utc = datetime.now(timezone.utc)
    record = dict(
        status="waiting",
        pid=os.getpid(),
        duration_seconds=seconds,
        started_utc=utc.isoformat(),
        expected_wake_utc=(utc + timedelta(seconds=seconds)).isoformat(),
        remote_polling=False,
        automatic_experiment_continuation=False,
    )
    with state.open("x") as f:
        json.dump(record, f, indent=2)
    print(json.dumps(record), flush=True)

    def stopped(signum, frame):
        raise InterruptedError(f"signal {signum}")

    previous = {s: signal.signal(s, stopped) for s in (signal.SIGTERM, signal.SIGINT)}
    try:
        while True:
            remaining = seconds - (time.monotonic() - start)
            if remaining <= 0:
                record["status"] = "completed"
                break
            time.sleep(min(60, remaining))
    except (InterruptedError, KeyboardInterrupt) as exc:
        record.update(status="cancelled", reason=str(exc))
    finally:
        for s, handler in previous.items():
            signal.signal(s, handler)
        record.update(
            elapsed_seconds=time.monotonic() - start,
            ended_utc=datetime.now(timezone.utc).isoformat(),
        )
        tmp = state.with_name(state.name + f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(record, indent=2) + "\n")
        os.replace(tmp, state)
        print(json.dumps(record), flush=True)
    return 0 if record["status"] == "completed" else 130


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seconds", type=float, required=True)
    p.add_argument("--state", type=Path, required=True)
    a = p.parse_args()
    raise SystemExit(run(a.seconds, a.state))
