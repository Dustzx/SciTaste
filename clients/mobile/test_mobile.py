import asyncio
import json
import sys
import threading
import unittest
from http.client import HTTPConnection
from server import create, Agent

FIXTURE = """
import json, sys
def emit(**msg):
    print(json.dumps(msg), flush=True)
for line in sys.stdin:
    msg=json.loads(line)
    method=msg.get('method')
    params=msg.get('params')
    result={}
    if method=='initialize':
        result={'protocolVersion':1}
    elif method=='thread/start':
        assert params['sandbox']=='read-only'
        result={'thread':{'id':'t'}}
    elif method=='model/list':
        result={'data':[dict(model='fixture',supportedReasoningEfforts=[dict(reasoningEffort='low')])]}
    elif method=='turn/start':
        if params.get('model'):
            assert params['model']=='fixture' and params['effort']=='low'
            if params['input'][0]['text']=='ask':
                assert len(params['input'])==3 and params['input'][1]['type']=='image'
            else:
                assert len(params['input'])==1
        assert params['sandboxPolicy']['type']=='readOnly'
        emit(id=msg['id'],result={'turn':{'id':'a'}})
        for tid in ['other','t']:
            emit(method='item/completed',params={'threadId':tid,'turnId':'a','item':{'type':'agentMessage','text':tid}})
        emit(method='turn/completed',params={'threadId':'t','turn':{'id':'a','status':'completed'}})
        continue
    elif method=='session/new':
        result={'sessionId':'a'}
    elif method=='session/prompt':
        emit(method='session/request_permission',id=99,params={})
        continue
    elif msg.get('id')==99:
        assert msg['result']['outcome']['outcome']=='cancelled'
        for sid in ['b','a']:
            emit(method='session/update',params={'sessionId':sid,'update':{'sessionUpdate':'agent_message_chunk','content':{'type':'text','text':sid}}})
        emit(id=3,result={'stopReason':'end_turn'})
        continue
    if 'id' in msg: emit(id=msg['id'],result=result)
"""


class Mobile(unittest.TestCase):
    def setUp(self):
        self.s = create(
            0,
            {
                k: Agent(k, [sys.executable, "-u", "-c", FIXTURE], ".")
                for k in ("demo", "acp", "codex", "qwen")
            },
        )
        self.s.agents["qwen"] = self.s.agents["acp"].fresh()
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def tearDown(self):
        self.s.shutdown()
        self.s.server_close()
        for a in self.s.agents.values():
            asyncio.run_coroutine_threadsafe(a.close(), self.s.loop).result()
        self.s.loop.call_soon_threadsafe(self.s.loop.stop)
        self.s.worker.join()
        self.s.loop.close()

    def post(self, path, name="demo", token=None, **extra):
        client = HTTPConnection("127.0.0.1", self.s.server_port, timeout=5)
        client.request(
            "POST",
            path,
            json.dumps(dict(agent=name, text="test", **extra)),
            {"Authorization": token or self.s.auth},
        )
        res = client.getresponse()
        return res.status, json.loads(res.read())

    def test_history(self):
        self.assertEqual(self.post("/ask", slot="acp", name="acp", version="0")[0], 200)
        self.assertEqual(self.post("/reset", slot="acp", name="acp", version="1")[0], 200)
        self.assertEqual(self.post("/history", token="wrong", slot="demo")[0], 401)
        self.assertEqual(self.post("/history", slot="other")[0], 400)
        self.assertEqual(self.post("/history", slot="demo")[1]["turns"], [])
        with self.s.transcripts["demo"].lock:
            self.assertEqual(self.post("/history", slot="demo")[1], {"busy": True})
        status, first = self.post("/ask", slot="demo", version=0)
        self.assertEqual(status, 200)
        self.assertEqual(first["turns"][0][0], "test")
        self.assertIn("test", first["turns"][0][1])
        self.assertEqual(first["turns"][0][2], "demo")
        self.assertEqual(self.post("/history", slot="demo", version=1)[1], {"version": 1})
        self.assertEqual(self.post("/history", slot="acp")[1]["turns"], [])
        for path in ("/ask", "/reset"):
            self.assertEqual(self.post(path, slot="demo", version=0)[0], 409)
        self.assertEqual(self.post("/reset", slot="demo", version=1)[1]["turns"], [])
        self.assertEqual(self.post("/ask", slot="demo", version=1)[0], 409)

    def test_scoped_history(self):
        scope = dict(slot="codex", consent="qwen", question="st")
        status, shared = self.post("/shared", "qwen", version=0, **scope)
        self.assertEqual(status, 200)
        self.assertEqual(shared["turns"], [["st", "操作未授权a", "qwen"]])
        self.assertEqual(shared["receiver"], "qwen")
        self.assertEqual(self.post("/history", slot="qwen")[1]["turns"], [])
        self.assertEqual(self.post("/ask", "codex", slot="codex", version=1)[0], 409)
        self.assertEqual(self.post("/reset", "codex", slot="codex", version=1)[0], 200)

    def test_bounded_history(self):
        log = self.s.transcripts["demo"]
        for n in range(51):
            log.append(str(n), "answer", "demo", False)
        self.assertEqual(len(log.turns), 50)
        self.assertEqual(log.turns[0][0], "1")
        self.assertTrue(log.trimmed)
        log.append("new", "x" * 300000, "demo", False)
        self.assertLess(len(log.turns[-1][1]), 250000)
        log.clear()
        self.assertFalse(log.trimmed)

    def test_access(self):
        self.assertEqual(self.post("/agents", token="wrong")[0], 401)
        self.assertEqual(self.post("/ask", "unknown")[0], 400)
        self.assertEqual(self.post("/ask", token="wrong")[0], 401)
        self.assertEqual(self.post("/run")[0], 404)
        with self.s.locks["demo"]:
            self.assertEqual(self.post("/ask")[0], 409)
            self.assertEqual(self.post("/reset")[0], 409)
        self.assertIn("test", self.post("/ask")[1]["text"])

    def test_scoped_model_and_consent(self):
        options = dict(model="fixture", effort="low")
        self.assertEqual(self.post("/shared", "codex", **options)[0], 400)
        self.assertEqual(self.post("/shared", "codex", consent="qwen", **options)[0], 400)
        self.assertEqual(self.post("/shared", "qwen", consent="qwen", **options)[0], 400)
        self.assertEqual(self.post("/shared", "codex", consent="codex", pictures="x")[0], 400)
        self.assertEqual(
            self.post("/shared", "codex", consent="codex", **options), (200, {"text": "t"})
        )
        self.assertIsNone(self.s.agents["codex"].session)

    def test_adapters(self):
        self.assertEqual(self.post("/ask", "codex"), (200, {"text": "t"}))
        self.assertEqual(self.post("/ask", "acp"), (200, {"text": "操作未授权a"}))
        self.assertEqual(self.post("/reset", "acp")[0], 200)
        self.assertIsNone(self.s.agents["acp"].session)
        self.assertEqual(self.s.agents["codex"].session, "t")


if __name__ == "__main__":
    unittest.main()


class Durable(unittest.TestCase):
    def test_restore_isolation_and_clear(self):
        import sqlite3
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from server import Archive, Transcript

        with tempfile.TemporaryDirectory() as home, patch.object(
            Path, "home", return_value=Path(home)
        ):
            root = Path(home)
            with self.assertRaises(ValueError):
                Archive("../bad", root)
            store = Archive("personal", root)
            log = Transcript("codex", store)
            log.append("question", "answer", "qwen", True)
            with self.assertRaises(sqlite3.OperationalError):
                Archive("personal", root)
            with patch.object(
                store, "save", side_effect=sqlite3.OperationalError("full")
            ), self.assertRaises(sqlite3.OperationalError):
                log.clear()
            self.assertEqual(log.version, 1)
            store.close()
            for profile, workspace in [("other", root), ("personal", root / "project")]:
                other = Archive(profile, workspace)
                self.assertEqual(Transcript("codex", other).turns, [])
                other.close()
            store = Archive("personal", root)
            resumed = Transcript("codex", store)
            self.assertEqual(resumed.snapshot(), log.snapshot())
            self.assertEqual(Transcript("qwen", store).turns, [])
            resumed.clear()
            store.close()
            store = Archive("personal", root)
            cleared = Transcript("codex", store)
            self.assertEqual((cleared.version, cleared.turns, cleared.receiver), (2, [], ""))
            store.close()

    def test_presence_only_reports_node_and_reuses_registration(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from urllib.error import HTTPError
        from server import Archive, announce

        origin = "https://example.org"
        sent = []

        def call(url, op, data, key=None):
            self.assertEqual(url, origin)
            sent.append((op, data, key))
            if op == "redeem":
                return {"node": "personal", "key": "proof"}
            if len(sent) == 3:
                raise HTTPError(url, 403, "removed", {}, None)

        with tempfile.TemporaryDirectory() as home, patch.object(
            Path, "home", return_value=Path(home)
        ), patch("server.threading.Thread") as task, patch(
            "server.time.sleep", side_effect=StopIteration
        ):
            store = Archive("personal", None)
            self.addCleanup(store.close)
            store.save("codex", {"private": "local"})
            announce(origin, store, call, lambda _: "invitation")
            with self.assertRaises(StopIteration):
                task.call_args.kwargs["target"]()
            announce(origin, store, call, lambda _: self.fail("duplicate registration"))
            task.call_args.kwargs["target"]()
            self.assertIsNone(store.read("presence:" + origin))
            self.assertEqual(
                sent,
                [("redeem", {"invite": "invitation"}, None)]
                + [("heartbeat", {"node": "personal", "protocol": "1"}, "proof")] * 2,
            )
