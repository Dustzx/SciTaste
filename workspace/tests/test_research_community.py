"""Isolated checks for public sharing, browser-local adoption, and account permissions."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import research_community as comm
import taste_profile as tp
import taste_workflow as tw


class Community(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = self.enterContext(patch.object(tw, "STORE", Path(folder.name)))
        self.login = {
            "name": "成员一",
            "password": "local password 1234",
            "look": [1, 1, 0, 0, 3],
        }
        self.view, self.token = comm.request("", dict(self.login, action="register"))
        self.uid = self.view["me"]["id"]
        self.post = {
            "action": "post",
            "actor": self.uid,
            "direction": "keep",
            "dimension": "视觉设计",
            "rule": "同一视角并列对比",
        }

    def send(self, **data):
        return comm.request(self.token, dict(actor=self.uid, **data))[0]

    def test_account_boundary_and_revocation(self):
        with self.assertRaises(tw.TasteError):
            comm.request("", self.post)
        with self.assertRaises(tw.TasteError):
            comm.request("", dict(self.login, action="register"))
        with self.assertRaises(tw.TasteError):
            comm.request("", dict(self.login, action="login", password="unrelated pwd"))
        self.assertIsNone(comm.request("")[0]["me"])
        with self.assertRaises(tw.TasteError):
            self.send(action="outfit", look=[1, 0, 0, 0, "bad"])
        self.send(action="outfit", look=[5, 2, 2, 2, 0])
        self.send(action="logout")
        with self.assertRaises(tw.TasteError):
            comm.request(self.token, self.post)
        me, key = comm.request("", dict(self.login, action="login"))
        self.assertNotEqual(key, self.token)
        self.assertEqual(me["me"]["look"], [5, 2, 2, 2, 0])

    def test_explicit_public_fields_only(self):
        self.assertFalse(comm.request("")[0]["people"])
        self.send(action="visit", x=11, y=11)
        guest = comm.request("")[0]
        self.assertEqual(len(guest["people"]), 1)
        with patch.object(comm.time, "time", return_value=comm.time.time() + 36):
            self.assertFalse(comm.request("")[0]["people"])
        self.send(action="leave")
        self.assertFalse(comm.request("")[0]["people"])
        comm.request(
            self.token,
            dict(
                self.post,
                source="private quotes",
                project="private project",
                owner="private id",
            ),
        )
        guest = json.dumps(comm.request("")[0], ensure_ascii=False)
        self.assertIn("同一视角并列对比", guest)
        for item in [
            "private",
            self.token,
            self.login["password"],
            "verifier",
            "salt",
            "digest",
        ]:
            self.assertNotIn(item, guest)

    def test_ownership_and_credits(self):
        item = comm.request(self.token, self.post)[0]["cards"][0]
        other, key = comm.request(
            "", dict(self.login, name="成员二", action="register")
        )
        actor = other["me"]["id"]
        for uid in (self.uid, actor):
            with self.assertRaises(tw.TasteError):
                comm.request(key, {"action": "remove", "actor": uid, "id": item["id"]})
        chat = comm.request(
            key,
            {"actor": actor, "action": "reply", "card": item["id"], "message": "示例"},
        )[0]
        reply = chat["cards"][0]["replies"][0]
        self.assertEqual(reply["author"]["name"], "成员二")
        with self.assertRaises(tw.TasteError):
            self.send(action="unreply", id=reply["id"])
        viewer = tw.owner_id("e" * 64)
        self.assertIsNone(tp.match(viewer, "demo", "figure"))
        rule = {
            "action": "save",
            "revision": 0,
            "dimension": "视觉设计",
            "direction": "keep",
            "rule": "改写后",
            "project_id": "demo",
            "stages": ["figure"],
            "community_card": item["id"],
            "credit": {"nickname": "false"},
        }
        saved = tp.mutate(viewer, rule)["rules"][0]
        self.assertEqual(saved["credit"], {"id": item["id"], "nickname": "成员一"})
        self.assertIsNone(tp.match(viewer, "other", "figure"))
        self.assertIsNone(tp.match(viewer, "demo", "idea"))
        self.send(action="remove", id=item["id"])
        with comm.database() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM reply").fetchone()[0], 0)
        with self.assertRaises(tw.TasteError):
            tp.mutate(tw.owner_id("f" * 64), rule)
        self.assertEqual(
            tp.match(viewer, "demo", "figure")["rules"][0]["rule"], "改写后"
        )
        tp.mutate(viewer, {"action": "remove", "id": saved["id"], "revision": 1})
        self.assertIsNone(tp.match(viewer, "demo", "figure"))

    def test_pagination_and_input_limits(self):
        for invalid in [
            {"dimension": "other"},
            {"rule": " " * 10},
            {"rule": "x" * 401},
        ]:
            with self.assertRaises(tw.TasteError):
                comm.request(self.token, {**self.post, **invalid})
        with comm.database() as db:
            db.executemany(
                "INSERT INTO card(author,dimension,direction,rule,at) VALUES(?,?,?,?,?)",
                [(self.uid, "视觉设计", "keep", str(i), 10) for i in range(43)],
            )
        self.assertEqual(len(comm.request("")[0]["cards"]), 40)
        self.assertEqual(len(comm.request("", page=2)[0]["cards"]), 3)
        self.assertEqual(comm.request("", page=100)[0]["page"], 2)
        with self.assertRaises(tw.TasteError):
            comm.request("", page=-1)

    def test_templates_are_explicit_and_atomic(self):
        import taste_starters as ts

        presets = ts.catalog()["profiles"]
        self.assertEqual([len(p["items"]) for p in presets], [7, 7, 7])
        key = tw.owner_id("9" * 64)
        mix = [
            dict(presets[n]["items"][i], template=presets[n]["id"])
            for n, i in [(0, 2), (1, 3), (2, 4)]
        ]
        data = {
            "revision": 0,
            "action": "initialize",
            "project_id": "demo",
            "items": mix,
        }
        with self.assertRaises(tw.TasteError):
            tp.mutate(key, dict(data, items=mix + mix[:1]))
        self.assertEqual(tp.profile(key)["revision"], 0)
        result = tp.mutate(key, data)
        self.assertEqual(result["revision"], 3)
        self.assertEqual(
            [r["starter"] for r in result["rules"]], [p["name"] for p in presets]
        )
        self.assertIsNone(tp.match(key, "demo", "review"))
        self.assertIsNone(tp.match(key, "unrelated", "figure"))
        self.assertEqual(
            tp.match(key, "demo", "figure")["rules"][0]["rule"], mix[2]["rule"]
        )
        with self.assertRaises(tw.TasteError):
            tp.mutate(key, dict(data, revision=3))
        self.assertNotIn("output", result["rules"][0])
        self.assertFalse(comm.request("")[0]["cards"])

    def test_exhibit_slot_and_public_image(self):
        import base64
        import io

        from PIL import Image

        output = io.BytesIO()
        Image.new("RGB", (20, 20), "white").save(output, "PNG")
        img = base64.b64encode(output.getvalue()).decode()
        stand = {"slot": 2, "color": 1, "label": "小摊"}
        art = {"title": "对照", "output": "这是展品", "image": img}
        data = dict(self.post, work=art, stall=stand)
        first = comm.request(self.token, data)[0]
        card = first["stalls"][0]["card"]
        self.assertEqual(len(first["world"]["places"]), 7)
        self.assertEqual(len(first["world"]["spots"]), 18)
        self.assertNotIn(img, json.dumps(first))
        self.assertEqual(Image.open(io.BytesIO(comm.artwork(card))).format, "WEBP")
        guest, key = comm.request(
            "", dict(self.login, name="成员二", action="register")
        )
        actor = guest["me"]["id"]
        with self.assertRaises(tw.TasteError):
            comm.request(key, dict(data, actor=actor))
        self.assertEqual(len(comm.request("")[0]["cards"]), 1)
        with self.assertRaises(tw.TasteError):
            comm.request(
                key,
                {
                    "action": "place",
                    "actor": actor,
                    "card": card,
                    "stall": dict(stand, slot=5),
                },
            )
        with self.assertRaises(tw.TasteError):
            comm.request(self.token, dict(data, work=dict(art, image="not an image")))
        self.assertEqual(len(comm.request("")[0]["cards"]), 1)
        self.send(action="place", card=card, stall=dict(stand, slot=3))
        self.assertEqual(comm.request("")[0]["stalls"][0]["slot"], 3)
        self.send(action="pack")
        self.assertFalse(comm.request("")[0]["stalls"])
        self.assertEqual(len(comm.request("")[0]["cards"]), 1)
        self.send(action="place", card=card, stall=stand)
        self.send(action="remove", id=card)
        self.assertFalse(comm.request("")[0]["stalls"])
        with self.assertRaises(tw.TasteError):
            comm.artwork(card)

    def test_speech_is_ephemeral(self):
        import time

        stamp = int(time.time())
        self.send(action="visit", x=11, y=11, saying="临时短句")
        self.assertEqual(comm.request("")[0]["people"][0]["saying"], "临时短句")
        with patch.object(comm.time, "time", return_value=stamp + 16):
            self.assertFalse(comm.request("")[0]["people"][0]["saying"])
        self.send(action="leave")
        self.assertFalse(comm.request("")[0]["people"])
        self.assertNotIn(
            "临时短句".encode(),
            (tw.STORE / "community" / "square.sqlite3").read_bytes(),
        )

    def test_role_switch_keeps_author_and_scoped_progress(self):
        guest, key = comm.request(
            "", dict(self.login, name="成员二", action="register")
        )
        other = guest["me"]["id"]
        first = comm.request(self.token, self.post)[0]["cards"][0]
        look = [3, 0, 0, 1, 2]
        switched = self.send(action="role-create", name="分身", look=look)
        now = switched["me"]["id"]
        self.assertNotEqual(now, self.uid)
        self.assertEqual(first["author"], switched["cards"][0]["author"])
        self.assertEqual(len(switched["me"]["roles"]), 2)
        self.assertNotIn("roles", switched["cards"][0]["author"])
        self.assertNotIn("roles", comm.request("")[0])
        for cmd in [
            {"action": "role-switch", "role": other},
            {"action": "remove", "id": first["id"]},
            {"action": "stamp", "room": 0, "sequence": [2, 1, 0]},
        ]:
            with self.assertRaises(tw.TasteError):
                comm.request(self.token, dict(cmd, actor=now))
        with self.assertRaises(tw.TasteError):
            comm.request(key, {"action": "role-switch", "actor": other, "role": now})
        with self.assertRaises(tw.TasteError):
            self.send(action="outfit", look=look)
        for _ in range(2):
            result = comm.request(
                self.token,
                {"action": "stamp", "actor": now, "room": 0, "sequence": [1, 0, 2]},
            )[0]
        self.assertEqual(result["me"]["roles"][1]["stamps"], [0])
        self.assertFalse(result["me"]["roles"][0]["stamps"])
        comm.request(
            self.token, {"action": "visit", "actor": now, "room": 2, "x": 8, "y": 6}
        )
        self.assertEqual(comm.request(key)[0]["people"][0]["room"], 2)
        comm.request(
            self.token, {"actor": now, "action": "role-switch", "role": self.uid}
        )
        self.assertFalse(comm.request(key)[0]["people"])
        self.assertEqual(self.send(action="remove", id=first["id"])["cards"], [])

    def test_demo_import_only_once(self):
        import island_characters as roles

        with comm.database() as db:
            roles.initialize_demo(db, self.uid, comm.outfit)
        self.assertTrue(comm.request(self.token)[0]["me"]["local_pending"])
        result = self.send(
            action="role-local",
            name="本地研究员",
            look=[4, 3, 1, 2, 2],
            history="PRIVATE",
        )
        self.assertEqual(result["me"]["name"], "本地研究员")
        self.assertEqual(len(result["me"]["roles"]), 4)
        self.assertFalse(result["me"]["local_pending"])
        self.assertFalse(comm.request("")[0]["people"])
        self.assertFalse(comm.request("")[0]["cards"])
        self.assertNotIn("PRIVATE", json.dumps(result))
        with self.assertRaises(tw.TasteError):
            self.send(action="role-local", name="覆盖", look=[1, 1, 1, 1, 1])
        self.send(action="logout")
        again, _token = comm.request("", dict(self.login, action="login"))
        self.assertEqual(again["me"]["name"], "本地研究员")
