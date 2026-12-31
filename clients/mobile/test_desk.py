from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from desk import Desk, Invalid
from server import create, Archive, Agent
from test_mobile import FIXTURE


class DeskTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with patch.object(Path, "home", return_value=Path(tmp.name)):
            archive = Archive("example", None)
        self.addCleanup(archive.close)
        fixture = FIXTURE.replace(
            "elif method=='model/list':",
            """elif method=='account/rateLimits/read':
        assert __import__('os').environ['CODEX_HOME']=='fixture'
        result={'rateLimits':{'primary':{'usedPercent':37,'windowDurationMins':300}}}
    elif method=='model/list':""",
        )
        agents = dict(
            demo=Agent("demo", [], "."),
            codex=Agent("codex", [sys.executable, "-u", "-c", fixture], "."),
        )
        agents["codex"].profiles = {"second": "fixture"}
        self.server = create(0, agents, archive=archive)
        self.desk = self.server.desk
        self.addCleanup(self.stop)

    def stop(self):
        s = self.server
        s.server_close()
        s.loop.call_soon_threadsafe(s.loop.stop)
        s.worker.join()
        s.loop.close()

    def call(self, page, op="", text=""):
        return self.desk.request(
            self.server, dict(page=page, op=op, version=str(self.desk.state["version"]), text=text)
        )

    def test_channels(self):
        self.call("skills", "add", "rubric")
        self.call("skills", "group/3")
        self.call("tavi", "task", "private note")
        self.call("tavi", "tavi", "private chat")
        self.call("group", "experiment", "question one")
        result = self.call("group", "writing", "question two")
        self.assertIn("rubric", result["cards"][1]["body"])
        self.assertIn("question one", result["cards"][1]["body"])
        self.assertNotIn("private", str(result))
        self.assertNotIn("rubric", str(self.call("tavi")))
        self.call("skills", "remove/3")
        self.assertEqual(self.desk.state["enabled"]["group"], [])
        self.assertFalse(self.server.transcripts["demo"].turns)

    def test_profile(self):
        with self.assertRaises(Invalid):
            self.call("providers", "account/unknown")
        self.call("providers", "account/second")
        self.call("providers", "figure/codex")
        self.assertIn("63%", str(self.call("providers", "quota")))
        self.assertNotIn("fixture", str(self.call("providers")))
        self.assertIn("Codex · second", str(self.call("group", "figure", "review")))
        self.assertNotIn("63%", str(self.call("providers", "account/")))
        self.assertIsNone(self.server.agents["codex"].session)

    def test_feed(self):
        self.call("feed", "post", "sample")
        with self.assertRaises(Invalid):
            self.desk.request(self.server, dict(page="feed", op="delete/0", version="0"))
        self.call("feed", "reply/0", "comment")
        restored = Desk(self.desk.archive)
        self.assertIn("comment", str(restored.render(self.server, "feed")))
        self.assertNotIn("sample", str(self.call("feed", "delete/0")))
        self.assertFalse(Desk().state["feed"])

    def test_island_consent(self):
        from desk import Island

        events = []

        def call(origin, op, data, key=None):
            events.append((op, key))
            return {"cards": [], "session": "secret"}

        self.desk.island = Island(call, "https://example.org")
        with self.assertRaises(Invalid):
            self.call("island", "publish/证据标准", "example")
        self.desk.island = Island(call, "https://example.org", "member", "example")
        self.call("feed", "post", "private")
        self.assertEqual(events, [("login", None)])
        result = self.call("island", "publish/研究问题", "example")
        self.assertNotIn("secret", str(result))
        self.assertEqual(events[1:], [("post", "secret"), ("feed", None)])
