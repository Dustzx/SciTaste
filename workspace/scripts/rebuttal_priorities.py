"""Read-only minimum-response coverage and transparent cross-review work ordering."""

import math
from collections import Counter

MINIMUM_STATES = {
    "ready",
    "ready_limited",
    "partial",
    "missing",
    "editorial",
    "source_incomplete",
    "needs_check",
}
READY = {"ready", "ready_limited"}


def build(body, reviewers, changed_sources):
    policy = body.get("priority_policy")
    if not policy:
        return None
    reviewer_map = {r["id"]: r for r in reviewers}
    items = body["items"]
    evidence = {e["id"]: e for e in body["evidence"]}
    tasks = body.get("work_packages", [])
    task_map = {t["id"]: t for t in tasks}
    if len(tasks) != len(task_map):
        raise ValueError("Duplicate rebuttal work package")
    weights = policy.get("rating_weights", {}), policy.get("confidence_weights", {})
    for table in weights:
        if any(
            type(v) not in (int, float) or not math.isfinite(v) or not 0.5 <= v <= 2
            for v in table.values()
        ):
            raise ValueError("Reviewer weights must be finite and bounded")
    parts, assessments = {}, {}
    changed = set(changed_sources)
    strategy_changed = bool(changed & set(policy.get("strategy_source_keys", [])))
    for item in items:
        impact = item.get("decision_impact")
        if impact not in (1, 2, 3):
            raise ValueError("Explicit decision impact required")
        records = []
        for part in item["parts"]:
            if not part.get("id") or part["id"] in parts:
                raise ValueError("Unique subquestion identity required")
            minimum = part.get("minimum_response", {})
            mids = minimum.get("evidence_ids", [])
            tids = minimum.get("task_ids", [])
            if (
                minimum.get("state") not in MINIMUM_STATES
                or not minimum.get("criterion")
                or not minimum.get("basis")
                or type(minimum.get("required")) is not bool
                or not mids
                or any(e not in evidence for e in mids)
                or not tids
                or any(t not in task_map for t in tids)
            ):
                raise ValueError(
                    "Minimum response needs explicit criteria, basis, scope and registered references"
                )
            if minimum["state"] in READY and any(
                evidence[e]["state"]
                in {"missing", "needs_check", "source_incomplete", "editorial"}
                for e in mids
            ):
                raise ValueError("Absent evidence cannot pass a minimum response")
            if minimum["state"] == "ready_limited" and not minimum.get("qualification"):
                raise ValueError("Qualified readiness requires its explicit boundary")
            deps = {item["source_key"]} | {
                evidence[e]["source_key"] for e in set(mids + part["evidence_ids"])
            }
            stale = strategy_changed or bool(deps & changed)
            record = {
                "id": part["id"],
                "item_id": item["id"],
                "reviewer_id": item["reviewer_id"],
                "impact": impact,
                **minimum,
                "state": "needs_check" if stale else minimum["state"],
                "stale": stale,
            }
            records.append(record)
            parts[part["id"]] = record
        needed = [r for r in records if r["required"]]
        done = sum(r["state"] in READY for r in needed)
        collection = (
            "complete"
            if all(p["state"] == "verified" for p in item["parts"])
            else "incomplete"
        )
        if all(p["state"] == "editorial" for p in item["parts"]):
            collection = "editorial"
        if any(r["stale"] for r in records):
            collection = "needs_check"
        assessments[item["id"]] = {
            "collection": collection,
            "minimum_state": "ready"
            if needed and done == len(needed)
            else "partial"
            if done
            else "missing",
            "minimum_ready": done,
            "minimum_total": len(needed),
            "limited": sum(r["state"] == "ready_limited" for r in needed),
            "parts": records,
        }
    reviewer_stats = {}
    for rid, r in reviewer_map.items():
        required = [
            p for p in parts.values() if p["reviewer_id"] == rid and p["required"]
        ]
        # W/F repetition sharing a work package does not inflate reviewer weights.
        core = {}
        for p in required:
            if p["impact"] < 2:
                continue
            for tid in p["task_ids"]:
                core.setdefault(tid, []).append(p)
        core_ready = sum(all(p["state"] in READY for p in ps) for ps in core.values())
        rw = weights[0].get(str(r.get("rating")), 1.0)
        cw = weights[1].get(str(r.get("confidence")), 1.0)
        reviewer_stats[rid] = {
            "id": rid,
            "kind": r.get("kind", "human"),
            "rating": r.get("rating"),
            "confidence": r.get("confidence"),
            "weight": round(rw * cw, 3),
            "rating_weight": rw,
            "confidence_weight": cw,
            "weight_known": r.get("rating") is not None
            and r.get("confidence") is not None,
            "minimum_ready": sum(p["state"] in READY for p in required),
            "minimum_total": len(required),
            "core_ready": core_ready,
            "core_total": len(core),
            "core_deficit": round(1 - core_ready / len(core), 4) if core else 0,
        }
    results = []
    for task in tasks:
        if (
            not task.get("criterion")
            or not task.get("next_action")
            or task.get("effort") not in (1, 2, 3, 4, 5)
            or task.get("decision_impact") not in (1, 2, 3)
        ):
            raise ValueError(
                "Work package requires criterion, action and estimated effort band"
            )
        linked = [p for p in parts.values() if task["id"] in p["task_ids"]]
        if not linked or any(e not in evidence for e in task.get("evidence_ids", [])):
            raise ValueError("Unbound work package")
        waiting = [p for p in linked if p["required"] and p["state"] not in READY]
        per_reviewer = {}
        for p in linked:
            r = per_reviewer.setdefault(
                p["reviewer_id"],
                {
                    "item_ids": [],
                    "pending": False,
                    "ready": True,
                    "max_impact": 0,
                    "required_parts": 0,
                },
            )
            if p["item_id"] not in r["item_ids"]:
                r["item_ids"].append(p["item_id"])
            if p["required"]:
                r["required_parts"] += 1
                r["ready"] = r["ready"] and p["state"] in READY
            if p in waiting:
                r["pending"] = True
                r["max_impact"] = max(
                    r["max_impact"], min(p["impact"], task["decision_impact"])
                )
        for record in per_reviewer.values():
            if not record["required_parts"]:
                record["ready"] = False
        contributions = []
        for rid, r in per_reviewer.items():
            if not r["pending"]:
                continue
            rs = reviewer_stats[rid]
            value = r["max_impact"] * rs["weight"] * (1 + rs["core_deficit"])
            contributions.append(
                {
                    "reviewer_id": rid,
                    "impact": r["max_impact"],
                    "weight": rs["weight"],
                    "deficit": rs["core_deficit"],
                    "value": round(value, 3),
                }
            )
        raw = sum(c["value"] for c in contributions)
        # Effort is an explicit coarse planning estimate, not a measured runtime.
        priority = raw / math.sqrt(task["effort"])
        results.append(
            {
                **task,
                "reviewers": per_reviewer,
                "part_ids": [p["id"] for p in linked],
                "pending_parts": len(waiting),
                "minimum_ready": sum(
                    p["required"] and p["state"] in READY for p in linked
                ),
                "minimum_total": sum(p["required"] for p in linked),
                "state": "pending" if waiting else "minimum_ready",
                "lane": "core"
                if any(r["max_impact"] >= 2 for r in per_reviewer.values())
                else "editorial",
                "priority_value": round(priority, 3),
                "contributions": contributions,
                "pending_humans": sorted(
                    r
                    for r, v in per_reviewer.items()
                    if v["pending"] and reviewer_stats[r]["kind"] == "human"
                ),
                "collection_complete": not any(p["stale"] for p in linked)
                and all(
                    evidence[e]["state"] == "verified"
                    and evidence[e]["source_key"] not in changed
                    for e in task["evidence_ids"]
                ),
            }
        )
    remaining = [t for t in results if t["pending_parts"]]
    ordered, round_number = [], 1
    # Each round first reaches every still-underprepared human reviewer. Shared
    # packages cover several reviewers at once; repeats never multiply a vote.
    while remaining:
        active = [t for t in remaining if t["lane"] == "core"] or list(remaining)
        uncovered = {r for t in active for r in t["pending_humans"]}
        if not uncovered:
            ordered.extend(
                {**t, "round": round_number, "new_human_coverage": []}
                for t in sorted(active, key=lambda t: (-t["priority_value"], t["id"]))
            )
            remaining = [t for t in remaining if t not in active]
            round_number += 1
            continue
        while uncovered:
            candidates = [t for t in active if uncovered & set(t["pending_humans"])]
            if not candidates:
                break
            best = max(
                candidates,
                key=lambda t: (
                    len(uncovered & set(t["pending_humans"])),
                    t["priority_value"],
                    t["id"],
                ),
            )
            new = sorted(uncovered & set(best["pending_humans"]))
            ordered.append({**best, "round": round_number, "new_human_coverage": new})
            uncovered.difference_update(new)
            remaining.remove(best)
            active.remove(best)
        round_number += 1
    return {
        "policy": policy,
        "reviewers": reviewer_stats,
        "items": assessments,
        "tasks": results,
        "queue": ordered,
        "counts": dict(Counter(a["collection"] for a in assessments.values())),
        "minimum_items_ready": sum(
            a["minimum_state"] == "ready" for a in assessments.values()
        ),
        "minimum_parts_ready": sum(
            p["required"] and p["state"] in READY for p in parts.values()
        ),
        "minimum_parts_total": sum(p["required"] for p in parts.values()),
        "execution": "recommendation_only",
    }
