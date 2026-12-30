"""Qwen Code adapter. Only expose sessions created by this workbench."""

import asyncio
from contextlib import closing
from pathlib import Path
import secrets
import sqlite3
import threading
import time

from desktop_chat import ChatError
from mobile.agents import ProtocolError
from mobile.qwen import QwenAgent


class ManagedAgent(QwenAgent):
    def __init__(self, root, workspace, notify, config):
        super().__init__(root, workspace, notify)
        self.config = config

    def environment(self):
        return dict(
            super().environment(),
            OPENAI_BASE_URL=self.config["url"],
            OPENAI_API_KEY=self.config["key"],
            OPENAI_MODEL=self.config["model"],
        )


def schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS turns (
        seq INTEGER PRIMARY KEY, thread TEXT, native TEXT,
        turn TEXT UNIQUE, stamp INTEGER, prompt TEXT, reply TEXT, error TEXT)""")
    db.execute("CREATE INDEX IF NOT EXISTS history ON turns(thread, seq)")


class Qwen:
    title = "Qwen Code"
    capabilities = ["history", "resume", "stop"]

    def __init__(self, root, config=None):
        self.config = config
        self.root = Path(root).resolve(strict=True)
        self.workspace = self.root / "workspace"
        if self.workspace.is_symlink():
            raise ValueError("Qwen 工作目录不能是符号链接")
        self.workspace.mkdir(mode=0o700, exist_ok=True)
        QwenAgent(self.root, self.workspace)
        self.db = self.root / "workbench.sqlite"
        with closing(sqlite3.connect(self.db)) as db:
            schema(db)

    def account(self):
        return "Qwen · 工作站" if not self.config else "Qwen · " + self.config["id"][:12]

    def threads(self):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute("""SELECT thread, substr(prompt,1,120), '', stamp FROM turns
                 WHERE seq IN (SELECT max(seq) FROM turns GROUP BY thread)
                 ORDER BY seq DESC LIMIT 200""").fetchall()

    def directory(self, tid):
        if tid and not any(row[0] == tid for row in self.threads()):
            raise ChatError("未找到 Qwen 会话，请刷新")
        return str(self.workspace)

    def session(self, account, notify):
        return Session(self, notify)


class Session:
    def __init__(self, provider, notify):
        self.provider = provider
        self.notify = notify
        self.stop = threading.Event()

    def __enter__(self):
        if getattr(self, "ephemeral", False):
            self.db = sqlite3.connect(":memory:")
            schema(self.db)
        else:
            self.db = sqlite3.connect(self.provider.db)
        return self

    def __exit__(self, *args):
        self.db.close()

    def history(self, tid, cwd, cursor):
        rows = self.db.execute(
            """SELECT seq, turn, prompt, reply, error FROM turns
            WHERE thread=? AND seq<? ORDER BY seq DESC LIMIT 21""",
            (tid, int(cursor) if cursor else 2**63 - 1),
        ).fetchall()
        if not rows:
            raise ChatError("未找到 Qwen 历史")
        messages = []
        for _, _, prompt, reply, error in reversed(rows[:20]):
            messages.append(["user", prompt])
            if reply:
                messages.append(["assistant", reply])
            if error:
                messages.append(["info", error])
        return messages, str(rows[19][0]) if len(rows) > 20 else "", rows[0][1]

    def chat(self, tid, cwd, base, text):
        if text.lstrip().startswith("/"):
            raise ChatError("Qwen Code 未开放斜杠命令")
        row = self.db.execute(
            "SELECT native, turn FROM turns WHERE thread=? ORDER BY seq DESC LIMIT 1", (tid,)
        ).fetchone()
        if (tid and not row) or base != (row[1] if row else ""):
            raise ChatError("Qwen 对话已更新，请刷新后再发送")
        agent = (
            ManagedAgent(self.provider.root, cwd, self.notify, self.provider.config)
            if self.provider.config
            else QwenAgent(self.provider.root, cwd, self.notify)
        )
        asyncio.run(self.run(agent, tid or secrets.token_hex(16), row[0] if row else "", text))

    async def run(self, agent, tid, native, text):
        turn = secrets.token_hex(16)

        async def exchange():
            await agent.start(native)
            if self.stop.is_set():
                raise ChatError("已停止")
            pending = "Qwen 本轮未确认完成，请核对后再继续"
            with self.db:
                self.db.execute(
                    "INSERT INTO turns VALUES(NULL,?,?,?,?,?,?,?)",
                    (tid, agent.session, turn, time.time_ns() // 1000000, text, "", pending),
                )
            self.notify("thread", tid)
            self.notify("accepted", turn)
            answer = await agent.ask(text) or "本轮无文本回复"
            with self.db:
                self.db.execute(
                    "UPDATE turns SET reply=?,error='',stamp=? WHERE turn=?",
                    (answer, time.time_ns() // 1000000, turn),
                )
            self.notify("reply", answer)

        task = asyncio.create_task(exchange())
        deadline = time.monotonic() + 180
        try:
            while not task.done():
                if self.stop.is_set() or time.monotonic() >= deadline:
                    if agent.session:
                        try:
                            await asyncio.wait_for(
                                agent.send(
                                    method="session/cancel", params=dict(sessionId=agent.session)
                                ),
                                1,
                            )
                        except (OSError, asyncio.TimeoutError):
                            pass
                    reason = "已停止" if self.stop.is_set() else "Qwen 请求超时"
                    with self.db:
                        self.db.execute(
                            "UPDATE turns SET error=?, stamp=? WHERE turn=? AND error!=''",
                            (reason, time.time_ns() // 1000000, turn),
                        )
                    raise ChatError(reason)
                await asyncio.wait([task], timeout=0.1)
            await task
        except (ProtocolError, OSError) as exc:
            raise ChatError("Qwen 请求失败，请检查工作站登录、沙箱和会话状态") from exc
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            await agent.close()
