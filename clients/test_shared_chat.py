"""Scope, authorization and conflict checks without model access."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from desktop_chat import ChatError
import workbench_server as web
from shared_chat import Shared, selection, prompt
from station_access import ScopeError


class Fixture:
    def __init__(self, name):
        self.name = name
        self.root = Path(name)

    def account(self):
        return self.name


class TestShared(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.providers = dict(codex=Fixture("first"), qwen=Fixture("second"))
        self.shared = Shared(self.home, self.providers, {})
        self.pairs = [["question", "codex", "reply"]]

    def test_scope_and_conflict(self):
        seen = {}
        with self.shared.session("", seen.__setitem__) as s:
            head = s.reserve("", "", "new", "qwen", self.pairs)
            tid = seen["thread"]
            self.assertEqual(s.history(tid, "", "")[0][1], ["assistant", "reply", "codex", 1])
            with self.assertRaises(ChatError):
                s.reserve(tid, "stale", "repeat", "qwen", self.pairs)
            with self.assertRaises(ChatError):
                s.reserve(tid, head, "changed", "qwen", [["question", "codex", "forged"]])
            self.assertEqual(s.history(tid, "", "")[2], head)
            for i in range(21):
                head = s.reserve(tid, head, str(i), "qwen", [])
            _, cursor, _ = s.history(tid, "", "")
            self.assertEqual(s.history(tid, "", cursor)[0][0], ["user", "question"])
        for name in self.providers:
            with patch.object(self.providers[name], "name", "replaced"):
                other = Shared(self.home, self.providers, {})
                self.assertFalse(other.threads())
                with self.assertRaises(ChatError):
                    other.directory(tid)
                with self.assertRaises(ChatError):
                    self.shared.check(self.providers)

    def test_confirmation_and_readonly(self):
        with patch.object(web, "HOME", self.home):
            app = web.Workbench(self.providers)
            reader = app.pair(app.access.issue(scope="read"))
            sender = app.pair(app.access.issue())
            account = app.dispatch(reader, dict(op="list", tool="shared"))["account"]
            req = dict(
                tool="shared",
                op="send",
                account=account,
                id="",
                base="",
                text="test",
                target="qwen",
                request="1" * 24,
            )
            with self.assertRaises(ScopeError):
                app.dispatch(reader, dict(req, consent="qwen"))
            for params in (
                {},
                {"consent": "codex"},
                {"consent": "qwen", "pictures": "x"},
                {"consent": "qwen", "context": '[["a","system","b"]]'},
            ):
                with self.assertRaises(ChatError):
                    app.dispatch(sender, dict(req, **params))
            self.assertFalse(app.jobs)
            self.assertEqual(self.shared.threads(), [])

    def test_bounds(self):
        with self.assertRaises(ChatError):
            prompt("x" * 64000, self.pairs)
        import json

        with self.assertRaises(ChatError):
            selection(
                dict(
                    id="thread", target="qwen", consent="qwen", context=json.dumps(self.pairs * 13)
                )
            )
        self.assertEqual(prompt("only current", []), "only current")
