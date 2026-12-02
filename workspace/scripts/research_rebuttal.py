"""Source-indexed author-response workspaces and frozen submission artifacts."""

import hashlib
import json
import re
from pathlib import Path

import progress_board
import rebuttal_issue_map


def load(profile, indexed=None):
    config = profile.get("rebuttal") or {}
    key = config.get("source_key")
    if not key:
        return None
    indexed = indexed if indexed is not None else progress_board.sources()
    document = progress_board.source_document(key) if key in indexed else None
    if not document:
        raise ValueError("Author-response workspace must be explicitly indexed")
    body = json.loads(document["content"])
    if (
        body.get("schema_version") != 1
        or body.get("project_id") != profile["project_id"]
        or body.get("report_id") != profile["report_id"]
    ):
        raise ValueError("Author-response project identity mismatch")
    reviewers = body.get("reviewers", [])
    if (
        not isinstance(reviewers, list)
        or len(reviewers) > 30
        or len({r["id"] for r in reviewers}) != len(reviewers)
        or any(not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", r["id"]) for r in reviewers)
    ):
        raise ValueError("Invalid reviewer identities")
    limit = body["rules"]["response_character_limit"]
    if type(limit) is not int or not 1 <= limit <= 100000:
        raise ValueError("Invalid response character limit")
    if any(k not in indexed for k in body.get("source_keys", [])):
        raise ValueError("Unindexed author-response source")
    changed = []
    for source, sha in body.get("source_bindings", {}).items():
        path = indexed.get(source)
        if (
            not path
            or not path.is_file()
            or hashlib.sha256(path.read_bytes()).hexdigest() != sha
        ):
            changed.append(source)
    issue_map = rebuttal_issue_map.load(
        body.get("issue_map"),
        profile["project_id"],
        reviewers,
        indexed,
    )
    return {
        **body,
        "issue_map": issue_map,
        "workspace_sha256": hashlib.sha256(document["content"].encode()).hexdigest(),
        "source_key": key,
        "changed_sources": changed,
    }


def artifact(profile_root, project, identifier):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", project):
        raise ValueError("Invalid project identity")
    profile = json.loads((Path(profile_root) / (project + ".json")).read_text())
    if profile.get("project_id") != project:
        raise ValueError("Project mismatch")
    body = load(profile)
    record = next(
        (a for a in (body or {}).get("artifacts", []) if a["id"] == identifier), None
    )
    if not record:
        raise ValueError("Unknown frozen artifact")
    path = progress_board.sources().get(record["source_key"])
    if (
        not path
        or not path.is_file()
        or path.suffix.lower() != ".pdf"
        or path.stat().st_size > 32 * 1024 * 1024
    ):
        raise ValueError("Unavailable frozen PDF")
    blob = path.read_bytes()
    if (
        not blob.startswith(b"%PDF-")
        or hashlib.sha256(blob).hexdigest() != record["sha256"]
    ):
        raise ValueError("Submission artifact changed; review the binding first")
    return blob, re.sub(r"[^A-Za-z0-9_.-]", "_", path.name)
