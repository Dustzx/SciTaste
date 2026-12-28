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
