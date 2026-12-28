from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path

import pytest

from scitaste.state.research_state import ResearchState, ResourceBudget


@pytest.fixture
def research_state() -> ResearchState:
    return ResearchState(
        project_id="test-project",
        research_direction="Test reliable autonomous research decisions",
        target_domain="testing",
        resource_budget=ResourceBudget(
            gpu_hours=2.0,
            max_experiments=4,
            max_wall_time_hours=3.0,
            max_api_cost_usd=1.0,
        ),
    )


@pytest.fixture(scope="session")
def public_bindings():
    """Versioned test data. Never change a research manifest or grant execution authority."""
    return json.loads((Path(__file__).parent / "fixtures/public_bindings_v1.json").read_bytes())


def _public_data(tmp_path_factory, public_bindings, *, candidate: bool):
    source = Path(__file__).resolve().parents[1]
    root = tmp_path_factory.mktemp("public-fixture")
    for directory in ("configs", "docs"):
        shutil.copytree(source / directory, root / directory)
    # Only rebind references in the test copy. Pin both sides so changed inputs
    # cannot silently acquire a new digest during a run.
    replacements = public_bindings["replacements"]
    bindings = public_bindings["files"].copy()
    if candidate:
        # Review packages still reference the archived v7 corpus, while
        # candidate tests need a separate, internally consistent v7 fixture.
        bindings.update(public_bindings["candidate_files"])
    for name, (before, after) in bindings.items():
        path = root / name
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == before, name
        updated = re.sub(
            rb"[a-f0-9]{64}",
            lambda match: replacements.get(match[0].decode(), match[0].decode()).encode(),
            raw,
        )
        assert hashlib.sha256(updated).hexdigest() == after, name
        path.write_bytes(updated)
    return root


@pytest.fixture(scope="module")
def public_data(tmp_path_factory, public_bindings):
    return _public_data(tmp_path_factory, public_bindings, candidate=False)


@pytest.fixture(scope="module")
def candidate_data(tmp_path_factory, public_bindings):
    return _public_data(tmp_path_factory, public_bindings, candidate=True)


@pytest.fixture
def public_workspace(monkeypatch, public_data):
    monkeypatch.chdir(public_data)


@pytest.fixture
def public_candidate_workspace(monkeypatch, candidate_data):
    monkeypatch.chdir(candidate_data)


@pytest.fixture(scope="module")
def public_preflight(tmp_path_factory, public_bindings):
    # History cleanup changed Git IDs. Keep every source file digest intact and
    # check it against a real ancestor, with no fallback to the current checkout.
    root = tmp_path_factory.mktemp("public-preflight")
    source = Path(__file__).resolve().parents[1] / "configs/evaluation/preflight"
    for manifest in source.glob("qwen3vl2b_native_condition_path_v*.yaml"):
        raw = manifest.read_text(encoding="utf-8")
        original = re.search(r"^source_commit: ([0-9a-f]{40})$", raw, re.MULTILINE)
        assert original is not None
        commit = original.group(1)
        replacement = public_bindings["source_commits"][commit]
        (root / manifest.name).write_text(
            raw.replace(f"source_commit: {commit}", f"source_commit: {replacement}"),
            encoding="utf-8",
        )
    return root
