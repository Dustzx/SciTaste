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
