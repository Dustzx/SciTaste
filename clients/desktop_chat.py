"""Private per-operation Codex client. No mobile pairing or web RPC access."""

from pathlib import Path
import queue
import subprocess
import threading
import time
import uuid
import transcript
import mobile_linux
import linux_accounts as accounts


class ChatError(Exception):
    pass


def preference():
    return accounts.ROOT / ".selected-chat-account"


def selected():
    return accounts.selected_account()


def select(name):
    if name == accounts.DEFAULT or not accounts.NAME.fullmatch(name):
        raise ChatError("无效账号")
    accounts.profile(name)
    transcript.atomic(preference(), name + "\n")


class Session:
    # Only reuse the stdio transport. Mobile jobs and their state stay independent.
    send = transcript.RPC.send
    call = transcript.RPC.call
    listen = transcript.RPC.listen

    def __init__(self, name, notify):
        self.name = name
        self.notify = notify
        self.io = threading.Lock()
        self.events = threading.RLock()
        self.waiting = {}
        self.inbox = queue.Queue()
        self.stop = threading.Event()
        self.proc = None
        self.tid = self.turn = ""
        self.started = False
        self.pending = {}

    def event(self, msg):
        self.inbox.put(msg)

    def __enter__(self):
        if not self.name:
            raise ChatError("请先在资源管理中选择账号")
        exe = accounts.binary()
        home, _ = accounts.profile(self.name)
        env = accounts.environment(home, exe)
        if accounts.status(exe, env) != "已登录":
            raise ChatError("所选账号未登录，请到资源管理 → 账号管理重新选择")
        try:
            accounts.proxied(env)
        except (ValueError, OSError):
            raise ChatError("代理检查失败，未连接聊天服务")
        accounts.share_chats(home)
        self.proc = subprocess.Popen(
            [exe, "app-server", "--listen", "stdio://"],
            cwd=accounts.ROOT,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        threading.Thread(target=self.listen, daemon=True).start()
        try:
            self.call(
                "initialize",
                dict(
                    clientInfo=dict(name="scitaste_desktop", version="1.0"),
                    capabilities=dict(experimentalApi=True),
                ),
            )
            self.send(dict(method="initialized", params={}))
            return self
        except Exception:
            self.close()
            raise

    def close(self):
        if self.proc:
            try:
                self.proc.stdin.close()
            except OSError:
                pass
            try:
                self.proc.wait(3)
            except subprocess.TimeoutExpired:
                self.proc.terminate()
                try:
                    self.proc.wait(2)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait()

    def __exit__(self, *args):
        self.close()

    def check(self, tid, cwd):
        uuid.UUID(tid)
        meta = self.call("thread/read", dict(threadId=tid, includeTurns=False))["thread"]
        if meta["id"] != tid or meta.get("cwd") != cwd:
            raise ChatError("会话或目录已变化，请刷新后重试")
        return meta

    def history(self, tid, cwd, cursor=""):
        self.check(tid, cwd)
        params = dict(threadId=tid, sortDirection="desc", limit=6, itemsView="full")
        if cursor:
            params["cursor"] = cursor
        page = self.call("thread/turns/list", params)
        messages = []
        for turn in reversed(page["data"]):
            for row in transcript.ordered_turn(turn, None, paged=True):
                if row.get("role") == "trace":
                    trace = transcript.public_trace(turn.get("items", []))
                    notes = [x for x in trace["details"] if x["label"] in ("进度", "思考摘要")]
                    for label in ("思考摘要", "进度"):
                        last = next(
                            (x["text"] for x in reversed(notes) if x["label"] == label), None
                        )
                        if last and (not messages or messages[-1][1] != last):
                            messages.append(("progress", label + " · " + last))
                if row.get("role") in ("user", "assistant", "partial") and row.get("text"):
                    messages.append((row["role"], row["text"]))
            if turn.get("status") in ("failed", "interrupted"):
                messages.append(("info", "此轮未正常完成"))
        head = page["data"][0]["id"] if page["data"] else ""
        return messages, page.get("nextCursor") or "", head

    def latest(self, tid):
        page = self.call(
            "thread/turns/list",
            dict(threadId=tid, itemsView="notLoaded", limit=1, sortDirection="desc"),
        )
        return page["data"][0] if page["data"] else {}

    model = effort = ""
    pictures = ()

    def models(self):
        rows = []
        cursor = None
        for _ in range(8):
            page = self.call("model/list", dict(limit=100, cursor=cursor))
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

    def policy(self, turn=False):
        return transcript.policy("manual", turn)

    def chat(self, tid, cwd, base, text, branch=False):
        self.cwd = cwd
        if not Path(cwd).is_dir():
            raise ChatError("原工作目录不可用")
        if not text.strip() or len(text) > 64000:
            raise ChatError("请发送 1 至 64000 个字符")
        options = {}
        if self.model:
            row = next((r for r in self.models() if r["model"] == self.model), None)
            if not row or self.effort and self.effort not in row["efforts"]:
                raise ChatError("模型或思考深度已变化，请重新选择")
            options["model"] = self.model
            if self.effort:
                options["effort"] = self.effort
        inputs = [dict(type="text", text=text)]
        inputs.extend(dict(type="image", url=data) for data in self.pictures)
        params = dict(cwd=cwd, **self.policy())
        if branch:
            self.check(tid, cwd)
            if not base or self.latest(tid).get("id") != base:
                raise ChatError("原会话已切换轮次，请重新选择分支起点")
            try:
                thread = transcript.live_child(self, tid, cwd, base, self.policy())
            except ValueError as exc:
                raise ChatError("未能核对分支快照，请刷新后重试") from exc
        elif tid:
            meta = self.check(tid, cwd)
            last = self.latest(tid)
            if last.get("id", "") != base:
                raise ChatError("原对话有新消息，请刷新后确认再发送")
            if (meta.get("status") or {}).get("type") == "active" or last.get(
                "status"
            ) == "inProgress":
                raise ChatError("原对话正在执行，请等当前轮结束")
            if any(
                row[0] == tid for row in mobile_linux.writers(self.proc.pid, home=accounts.SHARED)
            ):
                raise ChatError("其他客户端仍持有原会话，请先关闭对应的对话标签页，再刷新")
            thread = self.call("thread/resume", dict(threadId=tid, excludeTurns=True, **params))[
                "thread"
            ]
            if (
                thread["id"] != tid
                or thread["cwd"] != cwd
                or (thread.get("status") or {}).get("type") == "active"
                or self.latest(tid).get("id", "") != base
            ):
                raise ChatError("无法确认原会话，未发送")
        else:
            thread = self.call("thread/start", params)["thread"]
        self.tid = thread["id"]
        self.notify("thread", self.tid)
        if self.stop.is_set():
            raise ChatError("发送已取消")
        self.started = True
        turn = self.call(
            "turn/start",
            dict(threadId=self.tid, input=inputs, **options, **self.policy(True)),
        )["turn"]
        self.turn = turn["id"]
        if not self.turn:
            raise ChatError("发送状态未知，请核对历史")
        self.notify("accepted", self.turn)
        self.stream()

    def respond(self, key, result):
        with self.events:
            if key not in self.pending:
                return
            del self.pending[key]
            self.send(dict(id=key, result=result))

    def stream(self):
        interrupt = None
        chunks = {}
        final = ""
        while True:
            if self.stop.is_set() and not interrupt:
                self.call("turn/interrupt", dict(threadId=self.tid, turnId=self.turn))
                interrupt = time.monotonic()
            if interrupt and time.monotonic() - interrupt > 15:
                raise ChatError("停止状态未确认，请核对历史")
            try:
                msg = self.inbox.get(timeout=0.25)
            except queue.Empty:
                if self.proc.poll() is not None:
                    raise ChatError("连接已关闭，请核对历史")
                continue
            p = msg.get("params") or {}
            method = msg["method"]
            belongs = p.get("threadId") == self.tid and p.get("turnId", self.turn) == self.turn
            if "id" in msg:
                if belongs and method in (
                    "item/commandExecution/requestApproval",
                    "item/fileChange/requestApproval",
                    "item/tool/requestUserInput",
                ):
                    self.pending[msg["id"]] = method
                    self.notify("request", (msg["id"], method, p))
                else:
                    self.send(
                        dict(id=msg["id"], error=dict(code=-32601, message="Unsupported request"))
                    )
                continue
            if not belongs:
                continue
            if method in ("item/started", "item/completed"):
                item = p.get("item") or {}
                if item.get("type") == "agentMessage" and item.get("phase") == "commentary":
                    if item.get("text"):
                        self.notify("progress", [("progress", item["text"])])
                    continue
                if item.get("type") in ("commandExecution", "fileChange", "mcpToolCall"):
                    self.notify(
                        "progress",
                        [
                            (
                                "progress",
                                "正在使用工具" if method == "item/started" else "工具调用结束",
                            )
                        ],
                    )
            if method == "item/agentMessage/delta":
                key = p.get("itemId")
                chunks[key] = chunks.get(key, "") + p.get("delta", "")
                self.notify("partial", chunks[key])
            elif method == "item/completed":
                item = p.get("item") or {}
                if item.get("type") == "agentMessage" and item.get("text"):
                    if item.get("phase") != "commentary":
                        final = item["text"]
                    self.notify("partial", item["text"])
            elif method == "turn/completed":
                turn = p["turn"]
                if turn.get("id") != self.turn:
                    continue
                if turn["status"] == "interrupted":
                    raise ChatError("已停止当前回复")
                if turn["status"] != "completed":
                    raise ChatError("本轮失败，请检查账号额度和网络，未自动重发")
                if not final:
                    msgs, _, head = self.history(self.tid, self.cwd)
                    if head == self.turn and msgs and msgs[-1][0] == "assistant":
                        final = msgs[-1][1]
                self.notify("reply", final or "本轮已完成，未收到文字回复。")
                return
