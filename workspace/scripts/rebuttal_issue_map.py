"""Validate a source-indexed opinion-to-strategy-to-evidence graph."""

import hashlib
import json

import progress_board
import rebuttal_priorities

STATES = {
    "verified",
    "partial",
    "missing",
    "needs_check",
    "editorial",
    "source_incomplete",
}


def load(config, project, reviewers, indexed):
    reviewer_records = list(reviewers)
    reviewer_ids = {r["id"] if isinstance(r, dict) else r for r in reviewer_records}
    key = (config or {}).get("source_key")
    if not key:
        return None
    doc = progress_board.source_document(key) if key in indexed else None
    if not doc:
        raise ValueError("Issue map must be explicitly indexed")
    body = json.loads(doc["content"])
    if body.get("schema_version") != 1 or body.get("project_id") != project:
        raise ValueError("Issue-map project mismatch")
    items, evidence, expected = (
        body.get("items", []),
        body.get("evidence", []),
        body.get("expected_items", {}),
    )
    if (
        not isinstance(items, list)
        or len(items) > 500
        or not isinstance(evidence, list)
        or len(evidence) > 300
    ):
        raise ValueError("Issue graph bounds exceeded")
    ids = {i["id"] for i in items}
    evidence_ids = {e["id"] for e in evidence}
    if len(ids) != len(items) or len(evidence_ids) != len(evidence):
        raise ValueError("Duplicate issue/evidence identity")
    if any(r not in reviewer_ids for r in expected):
        raise ValueError("Unknown reviewer in issue inventory")
    pairs = set()
    for item in items:
        pair = (item["reviewer_id"], item["code"])
        if (
            pair in pairs
            or item["reviewer_id"] not in reviewer_ids
            or item["source_key"] not in indexed
        ):
            raise ValueError("Duplicate or unregistered opinion")
        pairs.add(pair)
        if (
            item.get("state") not in STATES
            or not item.get("original_text")
            or not item.get("strategy")
        ):
            raise ValueError("Opinion requires source text, strategy and valid state")
        if any(r not in ids for r in item.get("related_ids", [])):
            raise ValueError("Unknown related opinion")
        if not item.get("parts"):
            raise ValueError("Opinion has no actual subquestion")
        for part in item["parts"]:
            if part.get("state") not in STATES or any(
                e not in evidence_ids for e in part.get("evidence_ids", [])
            ):
                raise ValueError("Invalid subquestion or evidence reference")
    for node in evidence:
        if (
            node.get("source_key") not in indexed
            or node.get("state") not in STATES
            or not node.get("locator")
        ):
            raise ValueError("Evidence must have a registered source and locator")
        inventory = node.get("candidate_inventory")
        if inventory is not None:
            groups = inventory.get("groups", []) if isinstance(inventory, dict) else []
            if (
                not isinstance(inventory, dict)
                or not isinstance(groups, list)
                or not 1 <= len(groups) <= 30
                or any(
                    not isinstance(g, dict)
                    or not g.get("name")
                    or type(g.get("count")) is not int
                    or g["count"] < 0
                    for g in groups
                )
                or type(inventory.get("total")) is not int
                or inventory["total"] != sum(g["count"] for g in groups)
            ):
                raise ValueError(
                    "Candidate inventory requires consistent groups and total"
                )
    expected_pairs = {(r, code) for r, codes in expected.items() for code in codes}
    changed = []
    for source, sha in body.get("source_bindings", {}).items():
        path = indexed.get(source)
        if (
            not path
            or not path.is_file()
            or hashlib.sha256(path.read_bytes()).hexdigest() != sha
        ):
            changed.append(source)
    for node in evidence:
        path = indexed[node["source_key"]]
        if not path.is_file() or hashlib.sha256(
            path.read_bytes()
        ).hexdigest() != node.get("source_sha256"):
            changed.append(node["source_key"])
    planning = rebuttal_priorities.build(
        body,
        [r if isinstance(r, dict) else {"id": r} for r in reviewer_records],
        changed,
    )
    return {
        **body,
        "planning": planning,
        "revision": hashlib.sha256(doc["content"].encode()).hexdigest(),
        "changed_sources": sorted(set(changed)),
        "coverage": {
            "expected": len(expected_pairs),
            "mapped": len(pairs & expected_pairs),
            "unmapped": sorted(r + "-" + c for r, c in expected_pairs - pairs),
            "unexpected": sorted(r + "-" + c for r, c in pairs - expected_pairs),
            "parts": sum(len(i["parts"]) for i in items),
        },
    }
