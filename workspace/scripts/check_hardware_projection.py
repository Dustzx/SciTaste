"""Synthetic hardware projection privacy and missing-field checks."""

import hardware_projection as hp

raw = {
    "machine_id": "private-host-canary",
    "connection": "private-connection-canary",
    "devices": [
        {
            "uuid": "private-device-canary",
            "index": 4,
            "name": "Example GPU",
            "total_memory_mb": 16384,
            "free_memory_mb": 12288,
            "gpu_utilization_percent": 0,
        }
    ],
    "host": {
        "cpu_utilization_percent": 12.5,
        "logical_cpu_count": 8,
        "memory_total_mb": 32768,
        "memory_available_mb": 24576,
    },
}
p = hp.project(raw)
assert p["devices"][0]["used_memory_mb"] == 4096
assert p["devices"][0]["gpu_utilization_percent"] == 0
assert "canary" not in str(p)
assert hp.project(None) is None
unknown = hp.project(
    {"devices": [{"total_memory_mb": 100, "free_memory_mb": 200}], "host": {}}
)
assert unknown["devices"][0]["used_memory_mb"] is None
assert unknown["host"]["cpu_utilization_percent"] is None
assert hp.number(float("nan")) is None
print({"passed_checks": 7, "remote_calls": 0})
