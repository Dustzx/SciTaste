"""Read-only memory-budget and compute diagnostics. Never authorizes admission."""
# ruff: noqa: RUF001 - Chinese UI labels use localized punctuation.

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import time

import resource_coordinator as gpu

LABELS = {
    "unknown": "观测待核验",
    "unclaimed_process": "存在未对齐预约的计算进程",
    "compute_bound": "计算繁忙，不能仅凭显存余量加任务",
    "budget_review_candidate": "显存预算与瞬时占用差距较大，待核峰值",
    "budget_review_sustained": "多次观测显示显存预算差距，待项目端复核",
    "exclusive_capacity_review": "小预算任务独占设备，待评估剩余显存共享或较小设备",
    "usage_exceeds_reserved": "实际占用高于登记预算，待核归属和峰值",
    "process_missing": "预约仍在，当前未见计算进程，待核执行阶段",
    "idle": "近期未见预约或计算进程，仍须按任务准入",
    "observed": "已观测，沿原预算协调",
    "observation_conflict": "跨入口观测有更新或冲突，待统一核验",
    "project_binding_unresolved": "预约的项目标识尚未对齐平台登记",
}


def diagnose(observation, claims, history=(), now=None):
    """Returns private diagnostics; explicit projections below redact raw data."""
    now = time.time() if now is None else now
    sid = observation["resource_id"]
    current = -5 <= now - gpu.timestamp(observation["observed_at"]) <= gpu.FRESH_SECONDS
    rows = []
    for device in observation["devices"]:
        uuid = device["uuid"]
        active = [c for c in claims if c.get("state") != "released" and uuid in c["device_uuids"]]
        processes = [p for p in observation.get("processes", []) if p.get("uuid") == uuid]
        total = device["total_memory_mb"]
        used = total - device["free_memory_mb"]
        budget = sum(c["peak_memory_mb"] + c["headroom_mb"] for c in active)
        activity = device.get("gpu_utilization_percent")
        if type(activity) is not int or not 0 <= activity <= 100:
            activity = None
        low_budget_use = (
            bool(active)
            and budget >= total * 0.5
            and used <= total * 0.35
            and budget - used >= total * 0.35
        )
        exclusive_capacity = (
            bool(active)
            and any(c.get("sharing_mode", "exclusive") == "exclusive" for c in active)
            and budget <= total * 0.5
            and used <= total * 0.35
        )
        # Observations after current allocations only; one instant cannot establish persistence.
        since = max((c["reserved_at"] for c in active), default=0)
        points = {}
        for sample in [*history, observation]:
            stamp = gpu.timestamp(sample["observed_at"])
            if (
                not since <= stamp <= now + 5
                or now - stamp > 3600
                or not isinstance(observation.get("boot_id"), str)
                or not observation["boot_id"]
                or sample.get("boot_id") != observation.get("boot_id")
                or sample.get("machine_id") != observation.get("machine_id")
                or sample.get("_resource_sha256") != observation.get("_resource_sha256")
            ):
                continue
            match = next((d for d in sample["devices"] if d["uuid"] == uuid), None)
            if match and match["total_memory_mb"] == total:
                previous = points.get(stamp)
                if previous:
                    old_activity, new_activity = (
                        previous.get("gpu_utilization_percent"),
                        match.get("gpu_utilization_percent"),
                    )
                    points[stamp] = {
                        **match,
                        "free_memory_mb": min(previous["free_memory_mb"], match["free_memory_mb"]),
                        "gpu_utilization_percent": max(old_activity, new_activity)
                        if type(old_activity) is int and type(new_activity) is int
                        else None,
                    }
                else:
                    points[stamp] = match
        ordered = sorted(points)
        sustained = (
            low_budget_use
            and len(ordered) >= 3
            and ordered[-1] - ordered[0] >= 600
            and all(
                total - d["free_memory_mb"] <= total * 0.35
                and type(d.get("gpu_utilization_percent")) is int
                and 0 <= d["gpu_utilization_percent"] <= 20
                for d in points.values()
            )
        )
        if not current:
            state = "unknown"
        elif (processes or device["occupied"]) and not active:
            state = "unclaimed_process"
        elif active and used > budget:
            state = "usage_exceeds_reserved"
        elif activity is not None and activity >= 80:
            state = "compute_bound"
        elif active and not device["occupied"]:
            state = "process_missing"
        elif low_budget_use:
            state = "budget_review_sustained" if sustained else "budget_review_candidate"
        elif exclusive_capacity:
            # A correctly sized small budget can still exclude other useful work.
            # This is a review hint, never permission to alter an existing claim.
            state = "exclusive_capacity_review"
        elif not active and not device["occupied"]:
            state = "idle"
        else:
            state = "observed"
        rows.append(
            {
                "device_uuid": uuid,
                "state": state,
                "label": LABELS[state],
                "used_memory_mb": used if current else None,
                "reserved_memory_mb": budget,
                "total_memory_mb": total,
                "gpu_utilization_percent": activity if current else None,
                "sample_count": len(points),
                "sample_span_seconds": ordered[-1] - ordered[0] if ordered else 0,
                "process_count": len(processes),
                "unknown_process_births": sum(p.get("start_ticks") is None for p in processes),
                "projects": sorted({c["project_id"] for c in active}),
                "claim_ids": [c["claim_id"] for c in active],
                "allocation_change_allowed": False,
            }
        )
    return {
        "resource_id": sid,
        "observed_at": observation["observed_at"],
        "devices": rows,
    }


def projection(report):
    """Qualitative operational hints only; no capacities, ratios, IDs or raw evidence."""
    findings = {row["state"] for row in report["devices"]}
    if report.get("unmapped_projects"):
        findings.add("project_binding_unresolved")
    return {
        "state": "review_only",
        "findings": sorted(findings),
        "labels": sorted({LABELS[state] for state in findings}),
        "allocation_change_allowed": False,
    }


def reports():
    import experiment_sync

    registry = gpu.registry()
    known_projects = {p["project_id"] for p in experiment_sync.projects()}
    if not (gpu.HOME / "coordination.sqlite").is_file():
        return []
    with gpu.transaction(readonly=True) as db:
        observations = [
            json.loads(body) for (body,) in db.execute("SELECT record FROM observations")
        ]
        claims = [
            {**json.loads(body), "state": state}
            for body, state in db.execute("SELECT record,state FROM claims WHERE state!='released'")
        ]
        # Bounded, local read; never a new remote polling loop.
        history = [
            json.loads(body)
            for (body,) in db.execute(
                "SELECT record FROM history WHERE action='observe' AND at>=? "
                "ORDER BY at DESC LIMIT 256",
                (time.time() - 3600,),
            )
        ]
    output = []
    for obs in observations:
        try:
            entry = gpu.resource(registry, obs["resource_id"])
            if obs.get("_resource_sha256") != gpu.fingerprint(entry):
                continue
            report = diagnose(
                obs,
                claims,
                [s for s in history if s.get("resource_id") == obs["resource_id"]],
            )
            for row in report["devices"]:
                for other in observations:
                    other_device = next(
                        (d for d in other["devices"] if d["uuid"] == row["device_uuid"]),
                        None,
                    )
                    if not other_device or other["resource_id"] == obs["resource_id"]:
                        continue
                    stamp, original = (
                        gpu.timestamp(other["observed_at"]),
                        gpu.timestamp(obs["observed_at"]),
                    )
                    original_device = next(
                        d for d in obs["devices"] if d["uuid"] == row["device_uuid"]
                    )
                    if (
                        other["machine_id"] != obs["machine_id"]
                        or stamp > original
                        or (stamp == original and other_device != original_device)
                    ):
                        row.update(
                            state="observation_conflict",
                            label=LABELS["observation_conflict"],
                            used_memory_mb=None,
                            gpu_utilization_percent=None,
                        )
            report["unmapped_projects"] = sorted(
                {
                    pid
                    for row in report["devices"]
                    for pid in row["projects"]
                    if pid not in known_projects
                }
            )
            output.append(report)
        except (ValueError, TypeError, KeyError, StopIteration):
            continue
    return output


def snapshot():
    try:
        return {report["resource_id"]: projection(report) for report in reports()}
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error):
        return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save-private", action="store_true")
    args = parser.parse_args()
    data = reports()
    result = {report["resource_id"]: projection(report) for report in data}
    if args.save_private:
        import experiment_sync

        if gpu.HOME.is_symlink():
            raise ValueError("Private resource directory cannot be linked")
        gpu.HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
        folder = gpu.HOME / "diagnostics"
        folder.mkdir(exist_ok=True, mode=0o700)
        path = folder / "UTILIZATION_AUDIT.json"
        if folder.is_symlink() or path.is_symlink():
            raise ValueError("Private diagnostics cannot be linked")
        experiment_sync.atomic_write(path, gpu.encoded(data).encode())
        os.chmod(path, 0o600)
    print(gpu.encoded(result))


if __name__ == "__main__":
    main()
