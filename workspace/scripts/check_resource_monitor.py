"""Synthetic observation-worker checks. No GPU, SSH or research task calls."""

import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import patch

import resource_coordinator as rc
import resource_monitor as monitor


def main():
    checks = []
    with (
        tempfile.TemporaryDirectory() as folder,
        patch.object(rc, "HOME", Path(folder)),
    ):
        assert monitor.snapshot()["enabled"] is False
        checks.append("monitoring defaults off")
        gate = threading.Event()
        entered = threading.Event()

        def sensor(entry):
            entered.set()
            gate.wait(3)
            return {"resource_id": entry["resource_id"], "outcome": "observed"}

        entries = [{"resource_id": "example", "availability": "long_term"}]
        with (
            patch.object(rc, "registry", return_value={"resources": entries}),
            patch.object(monitor, "collect", side_effect=sensor),
        ):
            assert monitor.trigger()["accepted"]
            assert entered.wait(2)
            assert monitor.trigger()["reason"] == "in_progress"
            monitor.configure(False)
            gate.set()
            deadline = time.monotonic() + 4
            while (
                monitor.snapshot()["phase"] == "querying"
                and time.monotonic() < deadline
            ):
                time.sleep(0.01)
            assert monitor.snapshot()["phase"] == "completed"
            assert monitor.snapshot()["enabled"] is False
            assert monitor.trigger()["reason"] == "cooldown"
        checks.append(
            "concurrent requests coalesce and completion preserves the monitoring switch"
        )
        checks.append("server cooldown prevents repeated browser queries")
        with patch.object(
            monitor.gpu_probe,
            "probe",
            side_effect=ValueError("private-connection-canary"),
        ):
            result = monitor.collect(entries[0])
            assert result == {"resource_id": "example", "outcome": "failed"}
            assert "canary" not in str(result)
        checks.append(
            "sensor failure never leaks connection errors or marks old observations fresh"
        )
        expired = {
            "resource_id": "expired",
            "availability": "until",
            "available_until": "2000-01-01T00:00:00+00:00",
        }
        with patch.object(monitor.gpu_probe, "probe") as probe:
            assert monitor.collect(expired)["outcome"] == "skipped_expired"
            probe.assert_not_called()
        checks.append("expired access windows are never contacted")
        assert (Path(folder) / "monitor.json").stat().st_mode & 0o077 == 0
        checks.append(
            "runtime observations and monitoring controls are stored privately"
        )
    print({"passed": len(checks), "checks": checks, "remote_calls": 0})


if __name__ == "__main__":
    main()
