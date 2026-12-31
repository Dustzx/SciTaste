"""Opt-in Qwen Code ACP host for the Linux workstation and mobile pairing service."""

import os
from pathlib import Path
import shutil

if __package__:
    from .agents import Agent, ProtocolError
else:
    from agents import Agent, ProtocolError


class QwenAgent(Agent):
    def __init__(self, root, workspace, notify=None):
        root = Path(root).resolve(strict=True)
        profile = root / "profile"
        modules = root / "node_modules"
        cli = "@qwen-code/qwen-code/cli-entry.js"
        work = Path(workspace).resolve(strict=True)
        if root == work or work in root.parents or profile in work.parents or work == profile:
            raise ValueError("请将工作目录和 Qwen 登录目录分开")
        if not (modules / cli).is_file() or not shutil.which("bwrap") or not shutil.which("node"):
            raise ValueError("需要安装 Qwen Code、Node.js 和 bubblewrap")
        for folder in (root, profile):
            folder.mkdir(mode=0o700, exist_ok=True)
            info = folder.lstat()
            if folder.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError("Qwen 专用目录须由当前用户独占，权限 700")
        # No host home, SSH agent, Codex credentials, or writable project mount.
        cmd = [
            shutil.which("bwrap"),
            "--die-with-parent",
            "--new-session",
            "--unshare-pid",
            "--unshare-ipc",
            "--ro-bind",
            "/usr",
            "/usr",
            "--dev",
            "/dev",
            "--proc",
            "/proc",
            "--tmpfs",
            "/tmp",
        ]
        for path in (
            "/bin",
            "/lib",
            "/lib64",
            "/etc/ssl/certs",
            "/etc/hosts",
            "/etc/resolv.conf",
            "/etc/nsswitch.conf",
        ):
            if Path(path).exists():
                cmd.extend(["--ro-bind", path, path])
        cmd.extend(
            [
                "--ro-bind",
                shutil.which("node"),
                "/node",
                "--ro-bind",
                str(modules),
                "/runtime/node_modules",
                "--bind",
                str(profile),
                "/profile",
                "--ro-bind",
                str(work),
                str(work),
                "--chdir",
                str(work),
                "/node",
                "/runtime/node_modules/" + cli,
                "--acp",
                "--approval-mode",
                "plan",
            ]
        )
        super().__init__("acp", cmd, work)
        self.notify = notify
        self.size = 0

    def environment(self):
        return {"PATH": "/usr/bin:/bin", "HOME": "/profile", "LANG": "C.UTF-8"}

    def on_text(self, text):
        self.size += len(text)
        if self.size > 100000:
            raise ProtocolError("回复过长，请核对工作站会话")
        super().on_text(text)
        self.progress = (self.progress + text)[-1200:]
        if self.notify:
            self.notify("partial", "".join(self.events))

    async def ask(self, text, model="", effort="", pictures=()):
        if text.lstrip().startswith("/") or model or effort or pictures:
            raise ProtocolError("Qwen Code 仅支持文字对话，未开放斜杠命令")
        self.size = 0
        return await super().ask(text)


class StationQwen(QwenAgent):
    """Reuse owner settings with an isolated phone profile, pinned to this pairing."""

    def __init__(self, tools, workspace):
        self.tools = tools
        self.config = tools.read()
        if not self.config.get("enabled"):
            raise ValueError("请先在工作站的 AI 工具中启用 Qwen Code")
        root = tools.root / self.config["id"] / "mobile"
        work = Path(workspace).resolve(strict=True)
        home = tools.root.resolve()
        if work.is_relative_to(home) or home.is_relative_to(work):
            raise ValueError("请使用与工作站配置分开的工作目录")
        if not root.exists():
            root.mkdir(mode=0o700)
            tools.prepare(root, self.config["model"])
        if root.is_symlink():
            raise ValueError("移动端配置目录不能是符号链接")
        super().__init__(root, work)

    def environment(self):
        return dict(
            super().environment(),
            OPENAI_BASE_URL=self.config["url"],
            OPENAI_API_KEY=self.config["key"],
            OPENAI_MODEL=self.config["model"],
        )

    async def ask(self, text, model="", effort="", pictures=()):
        try:
            live = self.tools.read()
        except Exception:
            live = {}
        if not live.get("enabled") or any(
            live.get(k) != self.config[k] for k in ("id", "url", "model", "key")
        ):
            await self.close()
            raise ProtocolError("工作站配置已停用或更改，请重新启动配对服务")
        return await super().ask(text, model, effort, pictures)
