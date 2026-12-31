import concurrent.futures
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4

import station_access as auth
from station_presence import Directory, Presence, preview, TTL_SECONDS
import workbench_server as web


class Pairing(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = auth.Access(self.root)

    def test_qwen_boundary(self):
        import os
        from qwen_workbench import Qwen

        home = self.root / "qwen"
        home.mkdir(mode=0o700)
        with patch.object(web, "HOME", self.root), patch.dict(
            os.environ, SCITASTE_QWEN_HOME=str(home)
        ):
            with self.assertLogs(level="WARNING"):
                self.assertNotIn("qwen", web.Workbench().providers)
            with patch("qwen_workbench.QwenAgent") as agent:
                desk = web.Workbench()
                qwen = desk.providers["qwen"]
                self.assertIsInstance(qwen, Qwen)
                reader = desk.pair(self.store.issue(scope="read"))
                sender = desk.pair(self.store.issue())

                def call(token, op, **args):
                    return desk.dispatch(token, dict(op=op, tool="qwen", **args))

                self.assertEqual(call(reader, "list")["threads"], [])
                with self.assertRaises(auth.ScopeError):
                    call(reader, "send")
                for extras in ({"model": "codex"}, {"pictures": "bad"}, {"effort": "high"}):
                    with self.assertRaises(web.chat.ChatError):
                        call(sender, "send", **extras)
                with self.assertRaises(web.chat.ChatError):
                    call(sender, "history", id="foreign")
                with qwen.session("", lambda *_: None) as session:
                    for i in range(21):
                        session.db.execute(
                            "INSERT INTO turns VALUES(NULL,?,?,?,?,?,?,?)",
                            ("q", "native", str(i), i, "question", "answer", ""),
                        )
                    session.db.commit()
                    page, cursor, base = session.history("q", "", "")
                    self.assertEqual((len(page), base), (40, "20"))
                    self.assertEqual(len(session.history("q", "", cursor)[0]), 2)
                    with self.assertRaises(web.chat.ChatError):
                        session.chat("q", "", "old", "new")
                    with self.assertRaises(web.chat.ChatError):
                        session.chat("q", "", "20", "/command")
                self.assertNotIn("native", json.dumps(call(reader, "history", id="q")))
                self.assertEqual(agent.call_count, 1)

    def test_browser_confirmation(self):
        a = self.store
        req = uuid4().hex
        with self.assertRaises(ValueError):
            a.begin(req)
        a.configure("private")
        manual = a.issue()
        item = a.begin(req)
        self.assertIsNone(a.redeem(item["code"], req))
        self.assertEqual(a.challenge(req), item["check"])
        self.assertFalse(a.decide(req, "invalid", True))
        self.assertTrue(a.decide(req, item["check"], True))
        with self.assertRaises(PermissionError):
            a.redeem("wrong", req)
        token = a.redeem(item["code"], req)
        grant = a.authorize(token, "send")
        self.assertEqual(grant["kind"], "private")
        self.assertTrue(a.pending(manual))
        with self.assertRaises(PermissionError):
            a.redeem(item["code"], req)
        a.revoke(grant["id"])
        with self.assertRaises(PermissionError):
            a.authorize(token, "history")
        rejected = a.begin(req)
        a.decide(req, rejected["check"], False)
        with self.assertRaises(PermissionError):
            a.redeem(rejected["code"], req)
        expired = a.begin(req)
        with patch.object(auth.time, "time", return_value=auth.time.time() + 121):
            self.assertIsNone(a.challenge(req))
            self.assertFalse(a.decide(req, expired["check"], True))
        a.configure("local")
        self.assertIsNone(a.challenge(req))

    def test_modes(self):
        s = self.store
        self.assertEqual(s.mode(), "local")
        with self.assertRaises(ValueError):
            s.configure("cloud")
        with self.assertRaises(ValueError):
            s.issue("private", "read")
        s.configure("private")
        local = s.redeem(s.issue())
        private = s.redeem(s.issue("private", "read"))
        s.authorize(private, "history")
        for op in ("stop", "send", "status", "mode", "pair", "revoke"):
            with self.assertRaises(auth.ScopeError):
                s.authorize(private, op)
        ticket = s.issue("private", "chat")
        s.configure("local")
        self.assertIsNone(s.redeem(ticket))
        with self.assertRaises(PermissionError):
            s.authorize(private, "history")
        s.authorize(local, "send")
        self.assertEqual(len(s.grants()), 1)
        self.assertNotIn(local, json.dumps(s.grants()))

    def test_single_use(self):
        ticket = self.store.issue()
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            values = list(pool.map(self.store.redeem, [ticket] * 6))
        self.assertEqual(sum(bool(v) for v in values), 1)
        data = self.store.path.read_bytes()
        self.assertNotIn(ticket.encode(), data)
        self.assertNotIn(next(v for v in values if v).encode(), data)
        self.assertEqual(self.store.path.stat().st_mode & 0o777, 0o600)

    def test_expiry(self):
        with patch("station_access.time.time", return_value=1000):
            token = self.store.redeem(self.store.issue())
            code = self.store.issue()
        with patch("station_access.time.time", return_value=1120):
            self.assertIsNone(self.store.redeem(code))
        with patch("station_access.time.time", return_value=1000 + auth.LIFETIME):
            with self.assertRaises(PermissionError):
                self.store.authorize(token, "list")

    def test_live_withdrawal(self):
        with patch.object(web, "HOME", self.root):
            app = web.Workbench()
            token = app.pair(self.store.issue())
            grant = app.dispatch(token, {"op": "access"})["pairing"]

            def drop(*args):
                self.store.revoke(grant["id"])
                return {"private": "must never be returned"}

            with patch.object(app, "operation", side_effect=drop):
                with self.assertRaises(PermissionError):
                    app.dispatch(token, {"op": "history"})


class PresenceContract(TestCase):
    def test_tenant_isolation_and_expiry(self):
        now = [10]
        directory = Directory(lambda: now[0])
        owner, other = str(uuid4()), str(uuid4())
        node = directory.bind(owner)
        body = Presence(node).payload()
        self.assertFalse(directory.online(owner, node))
        directory.heartbeat(owner, body)
        self.assertTrue(directory.online(owner, node))
        for method, arg in [
            (directory.heartbeat, body),
            (directory.revoke, node),
            (directory.online, node),
        ]:
            with self.assertRaises(PermissionError):
                method(other, arg)
        now[0] += TTL_SECONDS
        self.assertFalse(directory.online(owner, node))
        directory.revoke(owner, node)
        with self.assertRaises(PermissionError):
            directory.heartbeat(owner, body)

    def test_minimal_payload(self):
        with patch("socket.socket", side_effect=AssertionError("unexpected network")):
            data = preview()["exampleHeartbeat"]
        self.assertEqual(set(data), {"node", "protocol"})
        for name in (
            "project",
            "message",
            "password",
            "account",
            "ip",
            "owner",
            "cwd",
            "gpu",
            "token",
        ):
            with self.assertRaises(ValueError):
                Presence.parse(dict(data, **{name: "private"}))
        for change in [dict(node="hostname"), dict(protocol=True), dict(protocol=2)]:
            with self.assertRaises(ValueError):
                Presence.parse(dict(data, **change))
