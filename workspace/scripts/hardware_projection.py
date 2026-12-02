"""Allowlisted hardware readings for the installation's protected dashboard only."""

import math


def number(value, maximum=None):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        return None
    return value if maximum is None or value <= maximum else None


def project(observation):
    if not observation:
        return None
    devices = []
    for slot, d in enumerate(observation.get("devices", [])):
        total = number(d.get("total_memory_mb"))
        free = number(d.get("free_memory_mb"), total)
        devices.append(
            {
                "slot": slot,
                "index": number(d.get("index")),
                "name": str(d.get("name") or "GPU")[:120],
                "total_memory_mb": total,
                "free_memory_mb": free,
                "used_memory_mb": total - free
                if total is not None and free is not None
                else None,
                "gpu_utilization_percent": number(
                    d.get("gpu_utilization_percent"), 100
                ),
            }
        )
    host = observation.get("host") or {}
    return {
        "devices": devices,
        "host": {
            key: number(
                host.get(key), 100 if key == "cpu_utilization_percent" else None
            )
            for key in (
                "cpu_utilization_percent",
                "logical_cpu_count",
                "memory_total_mb",
                "memory_available_mb",
            )
        },
        "observed_at": observation.get("observed_at"),
    }
