"""Synthetic checks for response floors, fair coverage and reviewer weighting."""

import copy
import json

import rebuttal_priorities as planning


def fixture():
    reviewers = [
        {"id": "r1", "kind": "human", "rating": 5, "confidence": 3},
        {"id": "r2", "kind": "human", "rating": 6, "confidence": 5},
        {"id": "ai", "kind": "ai", "rating": None, "confidence": None},
    ]
    evidence = [
        {"id": key, "state": state, "source_key": "Example." + key}
        for key, state in [
            ("shared", "partial"),
            ("control", "missing"),
            ("fact", "verified"),
        ]
    ]
    body = {
        "priority_policy": {
            "rating_weights": {"5": 1.25, "6": 1.0},
            "confidence_weights": {"3": 1, "5": 1.2},
            "strategy_source_keys": ["Example.strategy"],
        },
        "evidence": evidence,
        "items": [],
        "work_packages": [],
    }
    for key, effort in [("shared", 1), ("control", 3), ("fact", 1)]:
        body["work_packages"].append(
            {
                "id": key,
                "title": key,
                "effort": effort,
                "decision_impact": 3,
                "criterion": "Matched support for the actual request",
                "next_action": "Existing source check only",
                "evidence_ids": [key],
            }
        )
    for rid, code, key, state, mstate in [
        ("r1", "W1", "shared", "partial", "partial"),
        ("r2", "W1", "shared", "partial", "partial"),
        ("r1", "W2", "control", "missing", "missing"),
        ("ai", "W1", "shared", "partial", "partial"),
        ("r2", "F1", "fact", "missing", "ready_limited"),
    ]:
        body["items"].append(
            {
                "id": rid + "-" + code,
                "reviewer_id": rid,
                "code": code,
                "decision_impact": 3,
                "source_key": "Example.review",
                "state": state,
                "parts": [
                    {
                        "id": rid + "-" + code + "-p",
                        "state": state,
                        "evidence_ids": [key],
                        "minimum_response": {
                            "state": mstate,
                            "required": True,
                            "criterion": "Specific minimum",
                            "basis": "Known support, explicitly scoped",
                            "evidence_ids": [key],
                            "task_ids": [key],
                            "qualification": "Only acknowledge the directly permitted limitation",
                        },
                    }
                ],
            }
        )
    return body, reviewers


def main():
    body, reviewers = fixture()
    p = planning.build(body, reviewers, [])
    checks = []
    assert p["queue"][0]["id"] == "shared"
    assert set(p["queue"][0]["new_human_coverage"]) == {"r1", "r2"}
    checks.append(
        "shared work reaches all uncovered human reviewers before a single-review repeat"
    )
    assert p["items"]["r2-F1"]["minimum_state"] == "ready"
    assert p["items"]["r2-F1"]["collection"] == "incomplete"
    checks.append(
        "an explicitly qualified minimum never turns absent empirical evidence into full collection"
    )
    assert p["reviewers"]["r1"]["weight"] == 1.25
    assert p["reviewers"]["r2"]["weight"] == 1.2
    assert (
        p["reviewers"]["ai"]["weight"] == 1 and not p["reviewers"]["ai"]["weight_known"]
    )
    checks.append(
        "actual rating and confidence have bounded effects; unknown AI fields stay neutral"
    )
    changed = planning.build(body, reviewers, ["Example.fact"])
    assert changed["items"]["r2-F1"]["minimum_ready"] == 0
    assert changed["items"]["r2-F1"]["collection"] == "needs_check"
    checks.append("stale source invalidates minimum readiness as well as collection")
    changed = planning.build(body, reviewers, ["Example.strategy"])
    assert changed["minimum_parts_ready"] == 0
    checks.append("changed decision scope requires rechecking the response floors")
    duplicate = copy.deepcopy(body)
    extra = copy.deepcopy(duplicate["items"][0])
    extra.update(id="r1-F2", code="F2")
    extra["parts"][0]["id"] = "r1-F2-p"
    duplicate["items"].append(extra)
    q = planning.build(duplicate, reviewers, [])
    a = next(t for t in p["tasks"] if t["id"] == "shared")
    b = next(t for t in q["tasks"] if t["id"] == "shared")
    assert a["priority_value"] == b["priority_value"]
    assert p["reviewers"]["r1"]["core_total"] == q["reviewers"]["r1"]["core_total"]
    checks.append(
        "duplicated W/F wording cannot multiply a reviewer weight or core deficit"
    )
    d = copy.deepcopy(body)
    d["items"][0]["decision_impact"] = 1
    d["items"][1]["decision_impact"] = 1
    d["items"][3]["decision_impact"] = 1
    q = planning.build(d, reviewers, [])
    assert q["queue"][0]["id"] == "control"
    checks.append(
        "a broadly linked minor item cannot displace a scientific minimum blocker"
    )
    d = copy.deepcopy(body)
    d["items"][0]["parts"][0]["minimum_response"]["required"] = False
    q = planning.build(d, reviewers, [])
    assert q["minimum_parts_total"] == p["minimum_parts_total"] - 1
    checks.append(
        "borrowed cross-review context is not a new mandatory reviewer demand"
    )
    for mutation in (
        "false_ready",
        "missing_qualification",
        "bad_task",
        "duplicate_part",
        "unbounded_weight",
    ):
        d = copy.deepcopy(body)
        if mutation == "false_ready":
            d["items"][2]["parts"][0]["minimum_response"]["state"] = "ready"
        elif mutation == "missing_qualification":
            d["items"][-1]["parts"][0]["minimum_response"]["qualification"] = ""
        elif mutation == "bad_task":
            d["items"][0]["parts"][0]["minimum_response"]["task_ids"] = ["unknown"]
        elif mutation == "duplicate_part":
            d["items"][1]["parts"][0]["id"] = d["items"][0]["parts"][0]["id"]
        else:
            d["priority_policy"]["rating_weights"]["5"] = float("nan")
        try:
            planning.build(d, reviewers, [])
        except ValueError:
            checks.append("reject " + mutation)
        else:
            raise AssertionError(mutation)
    print(
        json.dumps(
            {"passed_checks": len(checks), "checks": checks, "external_calls": 0}
        )
    )


if __name__ == "__main__":
    main()
