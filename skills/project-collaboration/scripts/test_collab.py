"""Isolated behavioral checks; never touches an actual project or chat."""

import argparse
import importlib.util
import json
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOL = Path(__file__).with_name("collab.py")
spec = importlib.util.spec_from_file_location("collab", TOOL)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Protocol(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "PLAN.md").write_text(
            "# Plan\n\n## Need\nRequire original images.\n\n## Other\nNothing.\n"
        )
        (self.root / "result.json").write_text('{"qualified":false,"note":"draft"}')
        self.s = m.initialize(self.root, "platform/collaboration", "fictional", ["main", "data"])
        for lane in ["main", "data"]:
            self.runop("join", lane=lane)

    def tearDown(self):
        self.temp.cleanup()

    def runop(self, command, lane="main", **kw):
        return m.execute(
            self.s, argparse.Namespace(command=command, lane=lane, owner=lane + "-session", **kw)
        )

    def payload(self, topic="need", kind="need", basis=None):
        return dict(
            topic=topic,
            kind=kind,
            title="Bound task",
            summary="Use original media with participant identities.",
            recipients=["data" if kind == "need" else "main"],
            basis=basis or [],
            refs=[m.bind(self.root, dict(path="PLAN.md", section="## Need"))],
            acceptance=["Check time visibility"],
            next_action="Review sources",
        )

    def publish(self, p, lane="main", expected=0):
        f = self.root / (p["topic"] + ".json")
        f.write_text(json.dumps(p))
        return self.runop("publish", lane=lane, file=str(f), expected=expected)

    def test_roles_and_exact_version_receipt(self):
        with self.assertRaises(ValueError):
            self.publish(self.payload(), lane="data")
        self.publish(self.payload())
        self.runop("ack", lane="data", topic="need", revision=1, disposition="seen")
        self.publish(self.payload(), expected=1)
        with self.assertRaises(ValueError):
            self.runop("ack", lane="data", topic="need", revision=1, disposition="adopted")
        row = self.s.export()["topics"][0]
        self.assertEqual(row["unread_by"], ["data"])
        self.assertFalse(row["receipts"])

    def test_section_drift_invalidates_dependents_but_unrelated_change_does_not(self):
        self.publish(self.payload())
        self.publish(
            self.payload("delivery", "delivery", [dict(topic="need", revision=1)]), lane="data"
        )
        p = self.root / "PLAN.md"
        p.write_text(p.read_text().replace("Nothing.", "Updated unrelated note."))
        self.assertFalse(any(r["issues"] for r in self.s.export()["topics"]))
        p.write_text(
            p.read_text().replace(
                "Require original images.", "Require both sides of the interaction."
            )
        )
        rows = {r["topic"]: r for r in self.s.export()["topics"]}
        self.assertIn("source_changed:PLAN.md", rows["need"]["issues"])
        self.assertIn("basis_stale:need", rows["delivery"]["issues"])
        with self.assertRaises(ValueError):
            self.runop("ack", lane="data", topic="need", revision=1, disposition="adopted")

    def test_new_requirement_revision_invalidates_old_delivery(self):
        self.publish(self.payload())
        self.publish(
            self.payload("delivery", "delivery", [dict(topic="need", revision=1)]), lane="data"
        )
        self.publish(self.payload(), expected=1)
        r = next(r for r in self.s.export()["topics"] if r["topic"] == "delivery")
        self.assertIn("basis_changed:need", r["issues"])

    def test_changes_requested_requires_revision_before_reuse(self):
        self.publish(self.payload())
        self.runop("ack", lane="data", topic="need", revision=1, disposition="changes_requested")
        self.assertIn("changes_requested:data", self.s.export()["topics"][0]["issues"])
        with self.assertRaises(ValueError):
            self.publish(
                self.payload("delivery", "delivery", [dict(topic="need", revision=1)]), lane="data"
            )
        self.publish(self.payload(), expected=1)
        self.publish(
            self.payload("delivery", "delivery", [dict(topic="need", revision=2)]), lane="data"
        )

    def test_claim_guard_and_no_timeout_takeover(self):
        self.runop("claim", lane="data", task="edit", paths=["result.json"], basis=None)
        with self.assertRaises(ValueError):
            self.runop("claim", lane="main", task="other-edit", paths=["result.json"], basis=None)
        self.runop("guard", lane="data", task="edit")
        (self.root / "result.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.runop("guard", lane="data", task="edit")
        with self.assertRaises(ValueError):
            m.execute(
                self.s, argparse.Namespace(command="join", lane="data", owner="different-session")
            )
        self.runop("release", lane="data", task="edit", note="Merged intentionally")
        self.runop("claim", lane="main", task="other-edit", paths=["result.json"], basis=None)

    def test_old_publish_and_path_escape_refused(self):
        p = self.payload()
        self.publish(p)
        with self.assertRaises(ValueError):
            self.publish(p)
        with self.assertRaises(ValueError):
            m.bind(self.root, dict(path="../PLAN.md"))
        with self.assertRaises(ValueError):
            m.bind(self.root, dict(path="PLAN.md", section="## Need", pointer="/need"))
        with self.assertRaises(ValueError):
            self.publish({**p, "topic": "bad", "lane": "data"})

    def test_atomic_concurrent_publish_one_winner(self):
        f = self.root / "proposal.json"
        f.write_text(json.dumps(self.payload("proposal", "proposal")))
        cmd = [
            "python3",
            str(TOOL),
            "--root",
            str(self.root),
            "publish",
            "--lane",
            "data",
            "--owner",
            "data-session",
            "--file",
            str(f),
            "--expected",
            "0",
        ]
        with ThreadPoolExecutor(2) as pool:
            results = list(
                pool.map(lambda _: subprocess.run(cmd, capture_output=True).returncode, range(2))
            )
        self.assertEqual(sorted(results), [0, 2])
        self.assertEqual(len(self.s.export()["topics"]), 1)

    def test_atomic_concurrent_claim_one_winner(self):
        def run(lane):
            return subprocess.run(
                [
                    "python3",
                    str(TOOL),
                    "--root",
                    str(self.root),
                    "claim",
                    "--lane",
                    lane,
                    "--owner",
                    lane + "-session",
                    "--task",
                    lane + "-edit",
                    "--paths",
                    "result.json",
                ],
                capture_output=True,
            ).returncode

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(run, ["main", "data"]))
        self.assertEqual(sorted(results), [0, 2])
        self.assertEqual(len(self.s.export()["claims"]), 1)

    def test_inbox_filters_context_but_never_forges_receipts(self):
        self.publish(self.payload())
        self.publish(self.payload("note", "finding"), lane="data")
        inbox = self.runop("inbox", lane="data")
        self.assertEqual([t["topic"] for t in inbox["action_required"]], ["need"])
        self.assertNotIn("refs", inbox["action_required"][0])
        self.assertEqual(len(self.s.export()["topics"][0]["receipts"]), 0)
        self.runop("ack", lane="data", topic="need", revision=1, disposition="seen")
        inbox = self.runop("inbox", lane="data")
        self.assertEqual(inbox["action_required"], [])
        self.assertEqual(inbox["current_needs"][0]["revision"], 1)
        self.assertEqual(self.runop("show", topic="need")["summary"], self.payload()["summary"])

    def test_json_pointer_and_transfer(self):
        ref = m.bind(self.root, dict(path="result.json", pointer="/qualified"))
        (self.root / "result.json").write_text('{"qualified":false,"note":"changed"}')
        self.assertEqual(m.bind(self.root, ref)["sha256"], ref["sha256"])
        self.runop(
            "handoff", lane="data", to_owner="next-data-session", note="Explicit owner handoff"
        )
        with self.assertRaises(ValueError):
            self.publish(self.payload("x", "proposal"), lane="data")
        m.execute(
            self.s,
            argparse.Namespace(
                command="publish",
                lane="data",
                owner="next-data-session",
                file=str(self.root / "x.json"),
                expected=0,
            ),
        )


if __name__ == "__main__":
    unittest.main()
