"""Public fixtures exercise validation without granting trust to historical inventories."""

import hashlib
from pathlib import Path

import pytest

from scitaste.resources import load_compute_resource_catalog


def test_public_catalog_binding_is_isolated_and_detects_drift(public_data, tmp_path):
    import shutil

    relative = Path("configs/resources/compute_catalog_v2.yaml")
    original = Path(__file__).resolve().parents[1] / relative
    before = hashlib.sha256(original.read_bytes()).digest()
    copied = public_data / relative
    assert copied.read_bytes() != original.read_bytes()
    load_compute_resource_catalog(copied)
    isolated = tmp_path / "resources"
    shutil.copytree(copied.parent, isolated)
    checkpoint = isolated / "gpu/checkpoints/qwen3_vl_2b_instruct_local.yaml"
    checkpoint.write_bytes(checkpoint.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="resource definition hash mismatch"):
        load_compute_resource_catalog(isolated / copied.name)
    assert hashlib.sha256(original.read_bytes()).digest() == before
