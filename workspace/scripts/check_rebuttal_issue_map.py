"""Synthetic opinion-graph coverage, references and stale-source checks."""

import copy
import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import rebuttal_issue_map as graph


def main():
    checks = []
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "review.md"
        source.write_text("Synthetic source")
        sha = hashlib.sha256(source.read_bytes()).hexdigest()
        indexed = {"Example.map": source, "Example.review": source}
        data = {
            "schema_version": 1,
            "project_id": "example",
            "expected_items": {"r1": ["W1", "F1"]},
            "items": [
                {
                    "id": "r1-W1",
                    "reviewer_id": "r1",
                    "code": "W1",
                    "source_key": "Example.review",
                    "original_text": "Actual issue",
                    "strategy": "Direct answer",
                    "state": "partial",
                    "parts": [{"state": "verified", "evidence_ids": ["existing"]}],
                }
            ],
            "evidence": [
                {
                    "id": "existing",
                    "state": "verified",
                    "source_key": "Example.review",
                    "locator": "Paragraph 1",
                    "source_sha256": sha,
                }
            ],
            "source_bindings": {"Example.review": sha},
        }

        def load():
            return graph.load({"source_key": "Example.map"}, "example", {"r1"}, indexed)

        with patch.object(
            graph.progress_board,
            "source_document",
            side_effect=lambda key: {"content": json.dumps(data)},
        ):
            x = load()
            assert x["coverage"]["mapped"] == 1 and x["coverage"]["unmapped"] == [
                "r1-F1"
            ]
            checks.append(
                "missing source entries remain visible, never counted as full coverage"
            )
            assert not x["changed_sources"]
            source.write_text("Updated source")
            assert load()["changed_sources"] == ["Example.review"]
            checks.append(
                "changed evidence invalidates freshness without rewriting the opinion"
            )
            original = copy.deepcopy(data)
            for bad in ("duplicate", "evidence", "related", "reviewer", "inventory"):
                data.clear()
                data.update(copy.deepcopy(original))
                if bad == "duplicate":
                    data["items"].append(copy.deepcopy(data["items"][0]))
                elif bad == "evidence":
                    data["items"][0]["parts"][0]["evidence_ids"] = ["unknown"]
                elif bad == "related":
                    data["items"][0]["related_ids"] = ["unknown"]
                elif bad == "inventory":
                    data["evidence"][0]["candidate_inventory"] = {
                        "total": 9,
                        "groups": [{"name": "Example", "count": 2}],
                    }
                else:
                    data["items"][0]["reviewer_id"] = "unregistered"
                try:
                    load()
                except ValueError:
                    checks.append("reject invalid " + bad)
                else:
                    raise AssertionError(bad)
    print({"passed_checks": len(checks), "checks": checks, "external_calls": 0})


if __name__ == "__main__":
    main()
