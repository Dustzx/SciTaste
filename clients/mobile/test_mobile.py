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
                for k in ("demo", "acp", "codex")
            },
        )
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
        self.s.agents["qwen"] = self.s.agents["acp"].fresh()
        self.s.locks["qwen"] = threading.Lock()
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
