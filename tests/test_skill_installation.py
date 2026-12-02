"""No-network installation into temporary assistant projects; standard library only."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("install_skills", ROOT / "scripts/install_skills.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SkillInstallationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="scitaste-install-test-")
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name)
        self.rows = setup.catalogue()

    def destination(self, host):
        return setup.destination(Namespace(dest=None, project=self.project, user=False, tool=host))

    def test_real_skill_tree_installs_for_each_host_without_runtime(self):
        for host in setup.HOST_DIRS:
            dest = self.destination(host)
            setup.install(dest, ["research-writing-figures"], self.rows)
            manifest = setup.installed_manifest(dest / "research-writing-figures")
            self.assertEqual(
                set(manifest["files"]), set(self.rows["research-writing-figures"]["files"])
            )
            for name in manifest["files"]:
                self.assertEqual(
                    (dest / "research-writing-figures" / name).read_bytes(),
                    (ROOT / "skills/research-writing-figures" / name).read_bytes(),
                )
            self.assertFalse((self.project / ".codex/config.toml").exists())
            self.assertFalse((self.project / "AGENTS.md").exists())

    def test_unmanaged_and_edited_skills_are_never_overwritten(self):
        dest = self.destination("codex")
        owned = dest / "research-report"
        owned.mkdir(parents=True)
        (owned / "SKILL.md").write_text("My own skill")
        with self.assertRaisesRegex(ValueError, "not installer-managed"):
            setup.install(dest, ["research-report"], self.rows, update=True)
        self.assertEqual((owned / "SKILL.md").read_text(), "My own skill")
        setup.install(dest, ["research-supplement"], self.rows)
        text = dest / "research-supplement/SKILL.md"
        text.write_text(text.read_text() + "\nMy customization\n")
        with self.assertRaisesRegex(ValueError, "Locally changed"):
            setup.install(dest, ["research-supplement"], self.rows, update=True)
        self.assertIn("My customization", text.read_text())

    def test_batch_preflight_and_managed_update(self):
        dest = self.destination("codex")
        setup.install(dest, ["research-report"], self.rows)
        with self.assertRaises(ValueError):
            setup.install(dest, ["research-supplement", "research-report"], self.rows)
        self.assertFalse((dest / "research-supplement").exists())
        setup.install(dest, ["research-report"], self.rows, update=True)
        self.assertEqual(
            setup.installed_manifest(dest / "research-report")["version"],
            self.rows["research-report"]["version"],
        )
        self.assertFalse((dest / ".scitaste-install.lock").exists())

    def test_extra_files_and_symlinked_entries_are_protected(self):
        dest = self.destination("codex")
        setup.install(dest, ["research-report"], self.rows)
        folder = dest / "research-report"
        (folder / "notes.txt").write_text("Do not delete")
        with self.assertRaisesRegex(ValueError, "Untracked"):
            setup.install(dest, ["research-report"], self.rows, update=True)
        (folder / "notes.txt").unlink()
        outside = self.project / "outside.md"
        outside.write_text("Private external content")
        entry = folder / "SKILL.md"
        entry.unlink()
        try:
            entry.symlink_to(outside)
        except OSError:
            self.skipTest("Symlinks not available to this user")
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            setup.installed_manifest(folder)
        self.assertEqual(outside.read_text(), "Private external content")

    def test_plain_python_cli_all_skills_verifies_offline(self):
        dest = self.project / "portable-skills"
        command = [sys.executable, str(ROOT / "scripts/install_skills.py")]
        installed = subprocess.run(
            [*command, "install", "--dest", str(dest), "--all"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(len(json.loads(installed.stdout)["skills"]), 11)
        verified = subprocess.run(
            [*command, "verify", "--dest", str(dest), "--all"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(verified.stdout)["status"], "verified")
        self.assertFalse((dest / "catalog.json").exists())

    def test_plugin_components_resolve_inside_repository(self):
        plugin = json.loads((ROOT / "plugin.json").read_text())
        compat = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertEqual(plugin["name"], compat["name"])
        self.assertEqual(plugin["version"], compat["version"])
        self.assertEqual((ROOT / compat["skills"]).resolve(), ROOT / "skills")
        self.assertEqual((ROOT / market["plugins"][0]["source"]["path"]).resolve(), ROOT)
        self.assertEqual(market["plugins"][0]["policy"]["installation"], "AVAILABLE")
        self.assertFalse((ROOT / "mcp.json").exists())


if __name__ == "__main__":
    unittest.main()
