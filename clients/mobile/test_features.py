import concurrent.futures
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import features as f


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.space = tempfile.TemporaryDirectory()
        self.addCleanup(self.space.cleanup)
        override = patch.object(f, "ROOT", Path(self.space.name))
        override.start()
        self.addCleanup(override.stop)
        self.q = dict(
            action="create", target="双端", title="我的提案", body="如何验证", nonce="abc"
        )
        self.pr = "https://github.com/example/research/pull/42"
        self.vote = dict(action="vote", id=1, support=True)
        f.board(self.q, "one", "作者")

    def test_votes(self):
        self.assertEqual(len(f.board(self.q, "one", "作者")["items"]), 1)
        self.assertEqual(
            f.board(dict(self.q, nonce="def", title="第二项"), "one", "作者")["items"][0]["id"], 2
        )
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda _: f.board(self.vote, "two", "成员"), range(10)))
        item = f.board({})["items"][0]
        self.assertEqual((item["score"], item["mine"], item["id"]), (1, 0, 1))
        self.assertEqual(f.board(self.vote, "three", "其他")["items"][0]["score"], 2)
        self.assertEqual(
            f.board(dict(self.vote, support=False), "three", "其他")["items"][0]["score"], 1
        )
        self.assertEqual(f.board(dict(order="new"))["items"][0]["id"], 2)
        self.assertEqual(
            f.board(dict(self.vote, support=False), "two", "成员")["items"][0]["id"], 2
        )

    def test_review(self):
        with self.assertRaises(ValueError):
            f.review(1, "已合并", "未提交")
        q = dict(action="link", id=1, pr=self.pr)
        for url in (
            "http://github.com/a/b/pull/3",
            self.pr + "?foo",
            "https://github.com.example/a/b/pull/1",
        ):
            with self.assertRaises(ValueError):
                f.board(dict(q, pr=url), "two", "开发者")
        for _ in range(2):
            view = f.board(q, "two", "开发者")
        self.assertEqual(len(view["items"][0]["prs"]), 1)
        with self.assertRaises(ValueError):
            f.board(dict(action="review", status="已合并"), "two", "开发者")
        f.review(1, "评审中", "等待测试")
        f.review(1, "已合并", "已验证")
        self.assertEqual(f.board({})["items"][0]["note"], "已验证")
        with self.assertRaises(ValueError):
            f.board(self.vote, "two", "开发者")

    def test_invites(self):
        with self.assertRaises(ValueError):
            f.member(self.vote, "fake")
        with self.assertRaises(ValueError):
            f.board(self.vote)
        with self.assertRaises(ValueError):
            f.board(dict(self.vote, id=-3), "two", "成员")
        token = f.register("成员")
        self.assertEqual(f.member(dict(self.vote, actor="other"), token)["items"][0]["mine"], 1)
        self.assertEqual(f.member(self.vote, token)["items"][0]["score"], 1)

    def test_pages(self):
        for i in range(21):
            f.board(dict(self.q, nonce=str(i)), "one", "作者")
        self.assertTrue(f.board({})["more"])
        self.assertEqual(len(f.board({"page": 1})["items"]), 2)

    def test_photos(self):
        import base64
        import io

        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow unavailable")
        buf = io.BytesIO()
        Image.new("RGB", (20, 20)).save(buf, format="WEBP", quality=80)
        encoded = base64.b64encode(buf.getvalue()).decode()
        for bad in ([encoded] * 4, [encoded, "not-an-image"], [encoded + "AAAA"], ["A" * 300004]):
            with self.assertRaises(ValueError):
                f.board(dict(self.q, nonce="bad", photos=bad), "one", "作者")
        self.assertEqual(len(f.board({})["items"]), 1)
        for _ in range(2):
            r = f.board(dict(self.q, nonce="test", photos=[encoded] * 3), "one", "作者")
            self.assertEqual(r["items"][0]["photos"], 3)
            self.assertNotIn(encoded, str(r))
        for index in range(3):
            self.assertEqual(f.board(dict(action="image", id=2, index=index))["image"], encoded)
        with self.assertRaises(ValueError):
            f.board(dict(action="image", id=2, index=3))
