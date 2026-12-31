"""Account isolation, public distribution and device lifecycle in disposable stores."""

import concurrent.futures
import io
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import service_hub as h
import station_link


class Hub(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store = patch.object(h.community.tw, "STORE", Path(tmp.name))
        store.start()
        self.addCleanup(store.stop)
        h.setup()
        self.creds = {"name": "研究员甲", "password": "example-passphrase"}
        self.user = h.dispatch("register", self.creds, "")["session"]

    def test_account_and_community(self):
        session = h.dispatch("login", self.creds, "")["session"]
        self.assertEqual(h.dispatch("home", {}, session)["name"], self.creds["name"])
        h.dispatch("post", dict(dimension=h.community.DIMENSIONS[0], rule="测试分享"), session)
        self.assertEqual(h.dispatch("feed", {}, "")["cards"][0]["text"], "测试分享")
        h.publish("公告", "测试公告")
        h.dispatch("read", dict(id="1"), self.user)
        self.assertEqual(h.dispatch("home", {}, session)["read"], 1)
        h.dispatch("logout", {}, session)
        with self.assertRaises(h.TasteError):
            h.dispatch("home", {}, session)

    def test_device_boundary(self):
        other = h.dispatch("register", dict(self.creds, name="研究员乙"), "")["session"]
        code = h.dispatch("invite", dict(label="设备甲"), self.user)["invite"]

        def redeem(_):
            try:
                return h.dispatch("redeem", dict(invite=code), "")
            except h.TasteError:
                return None

        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            (node,) = filter(None, pool.map(redeem, range(4)))
        self.assertEqual(h.dispatch("home", {}, other)["nodes"], [])
        item = h.dispatch("home", {}, self.user)["nodes"][0]
        self.assertTrue(item["online"])
        self.assertNotIn("proof", item)
        with patch.object(h.time, "time", return_value=item["seen"] + 90):
            self.assertFalse(h.dispatch("home", {}, self.user)["nodes"][0]["online"])
        pulse = dict(node=node["node"], protocol="1")
        for op, q, key in [
            ("home", {}, node["key"]),
            ("heartbeat", pulse, other),
            ("heartbeat", dict(pulse, path="/local"), node["key"]),
            ("send", {}, self.user),
            ("revoke", dict(node=node["node"]), other),
            ("publish", {}, self.user),
        ]:
            with self.assertRaises(h.TasteError):
                h.dispatch(op, q, key)
        h.dispatch("heartbeat", pulse, node["key"])
        h.dispatch("revoke", dict(node=node["node"]), self.user)
        with self.assertRaises(h.TasteError):
            h.dispatch("heartbeat", pulse, node["key"])

    def test_request_needs_same_account_live_station_and_single_use(self):
        other = h.dispatch("register", dict(self.creds, name="测试用户乙"), "")["session"]
        second = h.dispatch("login", self.creds, "")["session"]
        code = h.dispatch("invite", dict(label="工作站"), self.user)["invite"]
        station = h.dispatch("redeem", dict(invite=code), "")
        browser = h.dispatch("browser", dict(label="测试浏览器"), self.user)
        node = dict(node=station["node"])

        def pulse():
            return h.dispatch("heartbeat", dict(node, protocol="2"), station["key"])["request"]

        with self.assertRaises(h.TasteError):
            h.dispatch("connect", node, second)
        with self.assertRaises(h.TasteError):
            h.dispatch("heartbeat", dict(node=browser["node"], protocol="2"), browser["key"])
        self.assertEqual(pulse(), "")
        with self.assertRaises(h.TasteError):
            h.dispatch("connect", node, other)
        request = h.dispatch("connect", node, second)
        self.assertEqual(pulse(), request["request"])
        self.assertNotIn(request["request"], str(h.dispatch("home", {}, second)))
        claim = dict(node, **request)
        for unauthorized in (browser["key"], self.user, other):
            with self.assertRaises(h.TasteError):
                h.dispatch("consume", claim, unauthorized)
        with self.assertRaises(h.TasteError):
            h.dispatch("connect", node, second)
        self.assertTrue(h.dispatch("consume", claim, station["key"])["confirmed"])
        with self.assertRaises(h.TasteError):
            h.dispatch("consume", claim, station["key"])
        h.dispatch("connect", node, second)
        h.dispatch("logout", {}, second)
        self.assertEqual(pulse(), "")
        request = h.dispatch("connect", node, self.user)
        with patch.object(h.time, "time", return_value=int(h.time.time()) + 121):
            self.assertEqual(pulse(), "")
        h.dispatch("revoke", node, self.user)
        with self.assertRaises(h.TasteError):
            h.dispatch("consume", dict(node, **request), station["key"])

    def test_expired(self):
        item = h.dispatch("invite", dict(label="设备乙"), self.user)
        with patch.object(h.time, "time", return_value=item["expires"]):
            with self.assertRaises(h.TasteError):
                h.dispatch("redeem", dict(invite=item["invite"]), "")

    def test_station_and_skills(self):
        with h.server(0) as srv:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                invite = h.dispatch("invite", dict(label="电脑"), self.user)["invite"]
                creds = station_link.call(srv.origin, "redeem", dict(invite=invite))
                station_link.call(
                    srv.origin, "heartbeat", dict(node=creds["node"], protocol="1"), creds["key"]
                )
            finally:
                srv.shutdown()
        for name, item in h.catalog().items():
            with zipfile.ZipFile(io.BytesIO(h.bundle(name))) as files:
                self.assertEqual(set(files.namelist()), {name + "/" + f for f in item["files"]})
        with self.assertRaises(h.TasteError):
            h.bundle("../private")
        with self.assertRaises(ValueError):
            station_link.call("http://example.org", "heartbeat", {})
