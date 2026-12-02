"""Synthetic author-response source binding and frozen-artifact checks."""

import datetime as dt
import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import research_rebuttal as rb


def main():
    profile = {
        "project_id": "example",
        "report_id": "Example",
        "rebuttal": {"source_key": "Example.workspace"},
    }
    body = {
        "schema_version": 1,
        "project_id": "example",
        "report_id": "Example",
        "rules": {"response_character_limit": 1500},
        "reviewers": [{"id": "reviewer-a"}],
        "source_keys": ["Example.rules"],
        "artifacts": [],
    }
    checks = []
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        paper = root / "submitted.pdf"
        blob = b"%PDF-1.4\nSynthetic artifact, no real manuscript.\n"
        paper.write_bytes(blob)
        body["artifacts"] = [
            {
                "id": "main",
                "source_key": "Example.pdf",
                "sha256": hashlib.sha256(blob).hexdigest(),
            }
        ]
        indexed = {
            "Example.workspace": root / "workspace.json",
            "Example.rules": root / "rules.md",
            "Example.pdf": paper,
        }
        with (
            patch.object(rb.progress_board, "sources", return_value=indexed),
            patch.object(
                rb.progress_board,
                "source_document",
                side_effect=lambda key: {"content": json.dumps(body)},
            ),
        ):
            assert rb.load(profile)["rules"]["response_character_limit"] == 1500
            checks.append("workspace comes only from an explicitly indexed source")
            (root / "example.json").write_text(json.dumps(profile))
            assert rb.artifact(root, "example", "main")[0] == blob
            checks.append(
                "frozen actual artifact is served after byte SHA verification"
            )
            paper.write_bytes(blob + b"changed")
            try:
                rb.artifact(root, "example", "main")
            except ValueError:
                pass
            else:
                raise AssertionError("Changed artifact accepted")
            checks.append("changed PDF cannot silently replace the submitted artifact")
            for project, artifact in [("../escape", "main"), ("example", "unknown")]:
                try:
                    rb.artifact(root, project, artifact)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Unregistered input accepted")
            checks.append("arbitrary paths and unregistered artifacts rejected")
            body["source_bindings"] = {"Example.rules": "missing-sha"}
            assert rb.load(profile)["changed_sources"] == ["Example.rules"]
            checks.append("changed review/rule sources are marked for rechecking")
            body["project_id"] = "other"
            try:
                rb.load(profile)
            except ValueError:
                pass
            else:
                raise AssertionError("Wrong project accepted")
            checks.append("project identity mismatch rejected")
    deadline = dt.datetime.fromisoformat("2030-10-31T23:59:59-12:00")
    assert (
        deadline.astimezone(dt.timezone(dt.timedelta(hours=8))).isoformat()
        == "2030-11-01T19:59:59+08:00"
    )
    checks.append("AoE deadline converts to the following day at 19:59:59 Beijing")
    print({"passed_checks": len(checks), "checks": checks, "external_calls": 0})


if __name__ == "__main__":
    main()
