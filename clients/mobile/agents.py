"""One isolated conversation per configured agent. No imports from private deployments."""

import asyncio
from copy import copy
import json
import os
import shutil
from pathlib import Path


class ProtocolError(Exception):
    pass


class Agent:
    def __init__(self, kind, command, workspace):
        self.kind = kind
        self.command = command
        self.workspace = str(Path(workspace).resolve(strict=True))
        self.process = self.session = None
        self.sequence = 0
        self.progress = ""
        self.events = []

    def fresh(self):
        # Keep the registered command and sandbox, never inherit a process or transcript.
        agent = copy(self)
        agent.process = agent.session = None
        agent.events = []
        agent.sequence = 0
        agent.progress = ""
        return agent

    async def send(self, **body):
        if self.kind == "acp":
            body["jsonrpc"] = "2.0"
        self.process.stdin.write(json.dumps(body).encode() + b"\n")
        await self.process.stdin.drain()

    async def receive(self):
        line = await self.process.stdout.readline()
        if not line:
            raise ProtocolError("助手已断开")
        message = json.loads(line)
        if "method" in message and "id" in message:
            if message["method"] == "session/request_permission" and self.kind == "acp":
                await self.send(id=message["id"], result={"outcome": {"outcome": "cancelled"}})
            else:
                await self.send(id=message["id"], error={"code": -32601, "message": "Unsupported"})
            self.events.append("操作未授权")
        return message

    async def call(self, method, **params):
        self.sequence += 1
        await self.send(id=self.sequence, method=method, params=params)
        while True:
            msg = await self.receive()
            if "method" in msg:
                if (
                    self.kind == "acp"
                    and method == "session/prompt"
                    and msg["method"] == "session/update"
                ):
                    data = msg["params"]
                    update = data["update"]
                    if (
                        data["sessionId"] == self.session
                        and update["sessionUpdate"] == "agent_message_chunk"
                    ):
                        chunk = update["content"]
                        if chunk["type"] == "text":
                            self.on_text(chunk["text"])
                continue
            if msg.get("id") == self.sequence:
                if "error" in msg:
                    raise ProtocolError(method + " 未成功，请检查工作站的登录和权限")
                return msg["result"]

    def on_text(self, text):
        self.events.append(text)

    def environment(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("SCITASTE_")}
        if self.kind == "codex" and getattr(self, "codex_home", None):
            env["CODEX_HOME"] = self.codex_home
            for key in ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL"):
                env.pop(key, None)
        return env

    async def start(self, resume=""):
        if not shutil.which(self.command[0]):
            raise ProtocolError("工作站未找到助手程序")
        self.process = await asyncio.create_subprocess_exec(
            *self.command,
            cwd=self.workspace,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
            limit=4 * 1024 * 1024,
            env=self.environment(),
        )
        info = dict(name="scitaste_mobile", version="0.1.0")
        if self.kind == "acp":
            result = await self.call(
                "initialize", protocolVersion=1, clientInfo=info, clientCapabilities={}
            )
            if result["protocolVersion"] != 1:
                raise ProtocolError("需要 ACP v1")
            if resume:
                if not result.get("agentCapabilities", {}).get("loadSession"):
                    raise ProtocolError("助手不支持恢复会话")
                await self.call("session/load", sessionId=resume, cwd=self.workspace, mcpServers=[])
                self.session = resume
            else:
                result = await self.call("session/new", cwd=self.workspace, mcpServers=[])
                self.session = result.get("sessionId")
                if not isinstance(self.session, str) or not self.session:
                    raise ProtocolError("助手未返回有效的会话编号")
        else:
            await self.call("initialize", clientInfo=info)
            await self.send(method="initialized", params={})
            result = await self.call(
                "thread/start",
                cwd=self.workspace,
                sandbox="read-only",
                approvalPolicy="never",
                ephemeral=True,
            )
            self.session = result["thread"]["id"]

    async def models(self):
        if self.kind != "codex":
            return []
        if not self.session:
            await self.start()

        rows = []
        cursor = None
        for _ in range(8):
            page = await self.call("model/list", limit=100, cursor=cursor)
            for entry in page["data"]:
                if entry.get("hidden") or not entry.get("model"):
                    continue
                efforts = [
                    e["reasoningEffort"]
                    for e in entry.get("supportedReasoningEfforts", [])
                    if e.get("reasoningEffort")
                ]
                rows.append(
                    dict(
                        model=entry["model"],
                        name=entry.get("displayName") or entry["model"],
                        efforts=efforts,
                    )
                )
            cursor = page.get("nextCursor")
            if not cursor:
                break
        return rows

    async def ask(self, text, model="", effort="", pictures=()):
        if self.kind == "demo":
            return "演示已收到「" + text + "」。这条回复在本机生成，没有调用模型。"
        self.events = []
        if not self.session:
            await self.start()
        prompt = [dict(type="text", text=text)]
        if self.kind == "acp":
            result = await self.call("session/prompt", sessionId=self.session, prompt=prompt)
            if result["stopReason"] != "end_turn":
                raise ProtocolError("请求未正常结束")
            return "".join(self.events)
        options = {}
        if model:
            rows = await self.models()
            row = next((r for r in rows if r["model"] == model), None)
            if not row or effort and effort not in row["efforts"]:
                raise ProtocolError("所选模型或深度不可用")
            options["model"] = model
            if effort:
                options["effort"] = effort
        prompt.extend(dict(type="image", url=url) for url in pictures)
        result = await self.call(
            "turn/start",
            **options,
            threadId=self.session,
            input=prompt,
            sandboxPolicy={"type": "readOnly"},
            approvalPolicy="never",
        )
        turn = result["turn"]["id"]
        while True:
            msg = await self.receive()
            data = msg.get("params", {})
            if data.get("threadId") != self.session:
                continue
            if msg.get("method") == "item/started" and data.get("turnId") == turn:
                if data.get("item", {}).get("type") in ("commandExecution", "mcpToolCall"):
                    self.progress = "正在使用工具"
            if msg.get("method") == "item/completed" and data.get("turnId") == turn:
                item = data["item"]
                if item["type"] == "agentMessage" and item.get("phase") == "commentary":
                    self.progress = item.get("text", "")[:1200]
                elif item["type"] == "agentMessage":
                    self.events.append(item["text"])
            if msg.get("method") == "turn/completed" and data["turn"]["id"] == turn:
                if data["turn"]["status"] != "completed":
                    raise ProtocolError("请求未正常结束")
                return "\n\n".join(self.events)

    async def close(self):
        proc, self.process, self.session = self.process, None, None
        if proc:
            proc.stdin.close()
            try:
                await asyncio.wait_for(proc.wait(), 2)
            except asyncio.TimeoutError:
                if proc.returncode is None:
                    proc.kill()
                await proc.wait()

            # A sandbox supervisor can exit before the last child closes its pipe.
            async def drain():
                while await proc.stdout.read(65536):
                    pass

            try:
                await asyncio.wait_for(drain(), 2)
            except asyncio.TimeoutError:
                pass
