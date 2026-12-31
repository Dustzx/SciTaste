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

    def test_reminders_and_upgrade(self):
        self.call("tavi", "task", "legacy task")
        old = dict(self.desk.state)
        old.pop("deadlines")
        self.desk.archive.save("desk1", old)
        self.desk = Desk(self.desk.archive)
        self.assertEqual(self.call("pulse")["due"], 0)
        self.call("tavi", "task", "follow-up")
        for value in ("", "0", "-1", "50.0", "43201", "²"):
            with self.assertRaises(Invalid):
                self.call("tavi", "remind/1", value)
        with patch("desk.time.time", return_value=1000):
            self.call("tavi", "remind/1", "5")
            self.call("tavi", "done/0")
        self.desk = Desk(self.desk.archive)
        with patch("desk.time.time", return_value=1299):
            self.assertEqual(self.call("pulse")["due"], 0)
        with patch("desk.time.time", return_value=1300):
            self.assertEqual(self.call("pulse"), dict(version=4, due=1, lastDue=1300))
            self.assertIn("已到时间", str(self.call("tavi")))
            self.assertNotIn("follow-up", str(self.call("home")))
            self.assertNotIn("follow-up", self.desk.context(self.desk.state, "tavi", "tavi"))
            self.call("tavi", "remind/0", "2")
            self.assertEqual(self.call("pulse")["due"], 0)
            self.call("tavi", "cancel/0")
        self.assertEqual(self.call("pulse")["due"], 0)
        self.call("tavi", "done/0")
        self.assertEqual(self.desk.state["deadlines"], [])

    def test_read_while_writing(self):
        with self.desk.lock:
            self.assertEqual(self.call("pulse")["version"], 0)
            self.assertIn("Tavi", str(self.call("home")))
            with self.assertRaises(Invalid):
                self.call("tavi", "task", "not committed")

    def test_choose_only_on_request(self):
        self.server.agents["codex"].profiles["third"] = "test"
        for current in [None, 15, 20, 14]:
            with patch.object(
                self.desk,
                "invoke",
                side_effect=[("window", current), Invalid("offline"), ("other", 78)],
            ) as run:
                self.call("providers", "selectQuota")
                self.assertEqual(run.call_count, 3)
                self.assertTrue(all(c.args[3:] == ("", True) for c in run.call_args_list))
                self.assertEqual(self.desk.state["account"], "third" if current == 14 else "")
        self.assertEqual(self.desk.state["tavi"], [])
        self.assertEqual(Desk(self.desk.archive).state["quota"], "")
        with patch.object(self.desk, "invoke", return_value=("low", 5)):
            self.call("providers", "selectQuota")
            self.assertEqual(self.desk.state["account"], "third")
