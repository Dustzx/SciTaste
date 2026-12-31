"""Only isolated presentation and client PRs can use the smaller CI suite."""

import runpy
from pathlib import Path

import pytest

needs_native = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / ".github/scripts/native_scope.py")
)["needs_native"]


def test_client_only_pull_request():
    paths = [b"clients/mobile/server.py", b"site/index.html", b"README.md", b"workspace/web/a.js"]
    assert not needs_native("pull_request", paths)
    assert needs_native("push", paths)
    assert needs_native("workflow_dispatch", paths)
    assert needs_native("pull_request", [])


@pytest.mark.parametrize(
    "other",
    [
        b"src/scitaste/cli.py",
        b"tests/test_registry.py",
        b"configs/resources/catalog.yaml",
        b".github/workflows/ci.yml",
        b"workspace/scripts/check_workspace.py",
        b"clients-new/a",
        b"docs/research/data/file.yaml",
        b"unclassified\nsite/image.png",
    ],
)
def test_mixed_or_moved_files_still_run_native(other):
    assert needs_native("pull_request", [b"clients/test.py", other])
