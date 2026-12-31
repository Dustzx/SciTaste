"""Owner-only Qwen setup for the Linux station. No configuration RPCs."""

import asyncio
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import Request, ProxyHandler, HTTPRedirectHandler, build_opener
from urllib.error import HTTPError

from transcript import atomic

DEFAULT_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
PACKAGE = "@qwen-code/qwen-code"
VERSION = "0.34.0"
MODEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:/+-]{0,159}")


class SetupError(Exception):
    """Only messages safe to display to the owner."""


def validate(url, key, model=None):
    try:
        parts = urlsplit(url)
        host = parts.hostname
        port = parts.port
    except ValueError:
        raise SetupError("请检查服务地址和端口") from None
    local = host in ("127.0.0.1", "localhost", "::1")
    if (
        not host
        or port == 0
        or parts.username is not None
        or not re.fullmatch(r"https?://[A-Za-z0-9.\-:\[\]]+(/[A-Za-z0-9._~/-]*)?", url)
        or not (parts.scheme == "https" or (local and parts.scheme == "http"))
    ):
        raise SetupError("请填写 HTTPS 接口地址，不含账号、密钥或查询参数。本机回环可用 HTTP。")
    if not re.fullmatch(r"[!-~]{1,2048}", key):
        raise SetupError("请输入有效的 API Key，不能包含空格或换行")
    if model is not None and not MODEL.fullmatch(model):
        raise SetupError("请输入模型名称，或先获取模型列表")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def models(url, key):
    validate(url, key)
    request = Request(url + "/models", headers={"Authorization": "Bearer " + key})
    try:
        with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=10) as response:
            data = json.loads(response.read(1024 * 1024))
        names = sorted({item["id"] for item in data["data"] if MODEL.fullmatch(item["id"])})
        if names:
            return names
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise SetupError("服务拒绝访问，请检查 API Key 和服务区域") from None
    except (OSError, ValueError, KeyError, TypeError):
        pass
    raise SetupError("无法获取列表。可手填模型名称，再测试连接。")


def private(folder):
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise SetupError("AI 工具目录须由当前用户独占，权限 700")
    return folder


class Tools:
    def __init__(self, home):
        self.root = Path(home) / "ai-tools"
        self.runtime = self.root / "runtime"
        self.file = self.root / "qwen.json"

    def installed(self):
        cli = self.runtime / "node_modules" / PACKAGE
        return (cli / "cli-entry.js").is_file() and json.loads(
            (cli / "package.json").read_text()
        ).get("version") == VERSION

    def missing(self):
        return [
            name
            for name in ("node", "bwrap", "npm")
            if (name != "npm" or not self.installed()) and not shutil.which(name)
        ]

    def install(self):
        private(self.root)
        if self.installed():
            return
        if self.missing():
            raise SetupError("请先安装系统依赖 " + "、".join(self.missing()))
        if self.runtime.exists():
            raise SetupError("已有安装目录异常，已保留原文件，请检查工作站。")
        with tempfile.TemporaryDirectory(dir=self.root) as tmp:
            result = subprocess.run(
                [
                    "npm",
                    "install",
                    "--prefix",
                    tmp,
                    "--ignore-scripts",
                    "--no-audit",
                    "--no-fund",
                    "--prefer-offline",
                    PACKAGE + "@" + VERSION,
                ],
                cwd=tmp,
                timeout=180,
                env={"HOME": str(Path.home()), "PATH": os.environ["PATH"]},
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
            )
            if (
                result.returncode
                or not (Path(tmp) / "node_modules" / PACKAGE / "cli-entry.js").is_file()
            ):
                raise SetupError("安装失败，请检查 npm 网络和 Node.js 版本。")
            Path(tmp).rename(self.runtime)

    def read(self):
        if not self.root.exists():
            return {}
        private(self.root)
        try:
            info = self.file.lstat()
        except FileNotFoundError:
            return {}
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise SetupError("请检查 Qwen 配置文件权限")
        cfg = json.loads(self.file.read_text())
        if not re.fullmatch("[a-f0-9]{32}", cfg["id"]):
            raise SetupError("无效的 Qwen 配置")
        validate(cfg["url"], cfg["key"], cfg["model"])
        return cfg

    def prepare(self, folder, model):
        if not self.installed():
            raise SetupError("请先安装 Qwen Code")
        modules = folder / "node_modules"
        modules.symlink_to(self.runtime / "node_modules", target_is_directory=True)
        settings = private(private(folder / "profile") / ".qwen")
        atomic(
            settings / "settings.json",
            json.dumps(
                {
                    "security": {"auth": {"selectedType": "openai"}},
                    "model": {"name": model},
                    "general": {"enableAutoUpdate": False},
                }
            ),
        )
        private(folder / "workspace")

    def configure(self, url, key, model, default=False):
        validate(url, key, model)
        private(self.root)
        old = self.read()
        if old and (url, key, model) == (old["url"], old["key"], old["model"]):
            self.toggle(True, default)
            return
        identity = secrets.token_hex(16)
        folder = private(self.root / identity)
        self.prepare(folder, model)
        cfg = dict(id=identity, url=url, key=key, model=model, enabled=True, default=default)
        self.provider(cfg)
        atomic(self.file, json.dumps(cfg))

    def toggle(self, enabled, default=False):
        cfg = self.read()
        if not cfg:
            raise SetupError("请先填写并保存配置")
        cfg.update(enabled=enabled, default=default)
        atomic(self.file, json.dumps(cfg))

    def provider(self, cfg):
        from qwen_workbench import Qwen

        return Qwen(self.root / cfg["id"], cfg)

    def test(self, url, key, model):
        validate(url, key, model)
        from qwen_workbench import ManagedAgent

        private(self.root)
        with tempfile.TemporaryDirectory(dir=self.root) as tmp:
            folder = Path(tmp)
            self.prepare(folder, model)
            agent = ManagedAgent(
                folder, folder / "workspace", None, dict(url=url, key=key, model=model)
            )

            async def probe():
                try:
                    await agent.start()
                    if not await agent.ask("Reply with OK only. Do not use tools."):
                        raise SetupError("未收到模型文字回复")
                finally:
                    await agent.close()

            try:
                asyncio.run(asyncio.wait_for(probe(), timeout=45))
            except Exception:
                raise SetupError(
                    "测试失败，请检查密钥、模型、服务地址与本机沙箱。原配置未变。"
                ) from None
