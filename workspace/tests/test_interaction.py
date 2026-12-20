"""Isolated interaction tests. Never use a live user's preference store."""

import json
import os
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import interaction as it
import taste_workflow as tw


class Choices(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        store = patch.object(tw, "STORE", self.dir)
        store.start()
        self.addCleanup(store.stop)
        env = patch.dict(os.environ, CODEX_THREAD_ID="fake-test-thread")
        env.start()
        self.addCleanup(env.stop)
        self.owner = tw.owner_id("a" * 64)
        self.other = tw.owner_id("b" * 64)
        self.file = self.dir / "deck.json"
        self.bounds = dict(project_id="test", stage="figure", scope="method")
        self.make(0)
        self.id = it.create(self.file)["id"]
        self.r = it.view(self.owner, self.id)
        self.payload = dict(
            id=self.id,
            action="done",
            selected=[self.r["cards"][0]["id"]],
            keep=["focus"],
            avoid=[],
            note="case first",
            reuse=True,
            revision=1,
            deck_sha=self.r["deck_sha"],
        )

    def make(self, i):
        (self.dir / "x.png").write_bytes(b"\x89PNG\r\n\x1a\n" + bytes([i]))
        card = dict(
            title="a",
            venue="fixture",
            figure="1",
            url="https://example.org/",
            traits=["focus", "other"],
            insight="group",
            asset_path="x.png",
        )
        self.file.write_text(json.dumps(dict(self.bounds, title="test", cards=[card])))

    def test_wakeup_reuse_and_withdraw(self):
        before = tw.context(self.owner, **self.bounds)
        with ThreadPoolExecutor(1) as pool:
            start = time.monotonic()
            wait = pool.submit(it.wait, self.id, 5, 0)
            time.sleep(0.12)
            self.assertFalse(wait.done())
            it.submit(self.owner, self.payload)
            self.assertEqual(wait.result(timeout=2)["event"]["action"], "done")
            self.assertLess(time.monotonic() - start, 2.5)
        self.assertEqual(it.wait(self.id, 0, 2)["state"], "timeout")
        ctx = tw.context(self.owner, **self.bounds)
        self.assertEqual(
            ctx["reference_choices"]["traits"], {"focus": dict(keep=1, avoid=0)}
        )
        self.assertNotEqual(before["context_sha256"], ctx["context_sha256"])
        self.assertIsNone(it.memory(self.other, self.bounds))
        self.assertIsNone(it.memory(self.owner, dict(self.bounds, scope="teaser")))
        self.assertEqual(it.listing(self.other), [])
        with self.assertRaises(tw.TasteError):
            it.view(self.other, self.id)
        with self.assertRaises(tw.TasteError):
            it.submit(self.owner, self.payload)
        it.submit(self.owner, dict(self.payload, revision=2, action="withdrawn"))
        self.assertEqual(tw.context(self.owner, **self.bounds), before)
        self.assertEqual(it.wait(self.id, 0, 2)["references"], [])

    def test_more_extend_and_private_default(self):
        it.submit(self.owner, dict(self.payload, action="more"))
        self.assertIsNone(it.memory(self.owner, self.bounds))
        self.assertEqual(it.wait(self.id, 0, 0)["event"]["action"], "more")
        with self.assertRaises(tw.TasteError):
            it.create(self.file, self.id)
        self.make(1)
        it.create(self.file, self.id)
        r = it.view(self.owner, self.id)
        self.assertEqual(len(r["cards"]), 2)
        self.assertEqual(r["state"], "open")
        self.assertEqual(it.wait(self.id, 0, 2)["state"], "timeout")
        it.submit(
            self.owner,
            dict(self.payload, revision=3, deck_sha=r["deck_sha"], reuse=False),
        )
        self.assertIsNone(it.memory(self.owner, self.bounds))
        self.assertEqual(it.wait(self.id, 0, 2)["event"]["note"], "case first")

    def test_no_implicit_rules_and_conflicts(self):
        it.submit(self.owner, dict(self.payload, keep=[], note=""))
        self.assertEqual(it.memory(self.owner, self.bounds)["traits"], {})
        it.submit(self.owner, dict(self.payload, revision=2))
        another = it.create(self.file)["id"]
        it.submit(self.owner, dict(self.payload, id=another, keep=[], avoid=["focus"]))
        self.assertEqual(
            it.memory(self.owner, self.bounds)["traits"]["focus"], dict(keep=1, avoid=1)
        )

    def test_check_source_and_thread(self):
        for kw in [
            dict(keep=["fake"]),
            dict(selected=["bad"]),
            dict(avoid=["focus"]),
            dict(deck_sha="bad"),
        ]:
            with self.assertRaises(tw.TasteError):
                it.submit(self.owner, dict(self.payload, **kw))
        with patch.dict(os.environ, CODEX_THREAD_ID="wrong"):
            with self.assertRaises(tw.TasteError):
                it.wait(self.id, 0, 0)
        it.submit(self.owner, self.payload)
        file = self.r["cards"][0]["asset"]["filename"]
        (tw.STORE / "assets" / file).write_bytes(b"bad")
        with self.assertRaises(tw.TasteError):
            it.wait(self.id, 0, 0)
