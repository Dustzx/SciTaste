"""First-run providers for the local desktop. No customer credentials are bundled."""

import asyncio
import base64
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import ssl
import subprocess
import sys
import tarfile
import tempfile
import threading
from urllib.request import Request, HTTPSHandler, HTTPRedirectHandler, build_opener
from urllib.error import HTTPError

import certifi
from agents import Agent, ProtocolError

DASH = "https://dashscope.aliyuncs.com/compatible-mode/v1"
VERSION = "0.180.0"
INTEGRITY = {
    "linux-x64": "J4NDVus5omTCK+onN+a8KFUcXmP2ddc3FB/FPikrGQfIU5eJyMZ/5gu5bvp49+9pbbvx2YwO6VDMqmT+arcyQg==",
    "win32-x64": "d2lvL89PG2IqUOoF66EeGOUP9swhXcXDrjcEUqf0oEwa6jUWbGGpi6pnZWugr4UsqsHNcPgMlA5JnHINRH6g0Q==",
    "darwin-arm64": "19IG8fNGmwNPqdkP9EusfDJKCP1iexr+WqpgUMSBD5fSstK25p4G+g4w43G1Mlu286PI+nFEDWyA1bjVSTxAJA==",
    "darwin-x64": "ActayWiZ1sOVQCZkZEMFzRB5eEYi8Baiesav+QLZSkwjH8ZTPMRVVM/9mRkHRXv0LYdsjYrEr8okKSPNiqmHCA==",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(request, timeout):
    ctx = ssl.create_default_context(cafile=certifi.where())
    return build_opener(HTTPSHandler(context=ctx), NoRedirect()).open(request, timeout=timeout)


def dash(key, messages=None):
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{8,1024}", key):
        raise ProtocolError("请输入百炼北京地域 API Key")
    data = (
        None
        if messages is None
        else json.dumps(dict(model="qwen-plus", messages=messages)).encode()
    )
    req = Request(
        DASH + ("/models" if data is None else "/chat/completions"),
        data,
        {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    try:
        with fetch(req, 15 if data is None else 120) as res:
            body = json.loads(res.read(2_000_000))
        if messages is None:
            if not any(m.get("id") == "qwen-plus" for m in body["data"]):
                raise ProtocolError("此密钥未提供 qwen-plus，请检查地域和模型权限")
            return
        answer = body["choices"][0]["message"]["content"]
        if isinstance(answer, str) and answer.strip():
            return answer
        raise ProtocolError("千问没有返回文字")
    except HTTPError as exc:
        raise ProtocolError("千问拒绝请求，请检查密钥、地域和额度") from exc
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        raise ProtocolError("无法连接千问，请检查网络后重试") from exc


class DashAgent(Agent):
    def __init__(self, key, folder):
        super().__init__("qwen", [], folder)
        self.key = key

    async def ask(self, text, model="", effort="", pictures=()):
        question = dict(role="user", content=text)
        answer = await asyncio.to_thread(dash, self.key, self.events[-12:] + [question])
        self.events = (self.events + [question, dict(role="assistant", content=answer)])[-12:]
        return answer

    async def close(self):
        self.events = []


def variant():
    machine = platform.machine().lower()
    arch = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(machine)
    name = f"{sys.platform}-{arch}"
    if name not in INTEGRITY:
        raise ProtocolError("当前系统不支持自动安装 Codex")
    return name


def install(folder, progress):
    name = variant()
    exe = "codex.exe" if sys.platform == "win32" else "codex"
    final = folder / f"codex-{VERSION}-{name}"
    if (final / exe).is_file():
        return str(final / exe)
    url = f"https://registry.npmjs.org/@openai/codex/-/codex-{VERSION}-{name}.tgz"
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        files = Path(tmp) / "bin"
        files.mkdir()
        archive = Path(tmp) / "release.tgz"
        digest = hashlib.sha512()
        with fetch(url, 60) as src, archive.open("wb") as dest:
            while chunk := src.read(512 * 1024):
                dest.write(chunk)
                digest.update(chunk)
                if dest.tell() > 300 * 1024 * 1024:
                    raise ProtocolError("Codex 安装包大小异常")
                progress("正在下载官方 Codex · " + str(dest.tell() // 1048576) + " MB")
        if digest.digest() != base64.b64decode(INTEGRITY[name]):
            raise ProtocolError("下载文件未通过完整性校验，请重新连接")
        progress("正在准备 Codex…")
        with tarfile.open(archive, "r:gz") as bundle:
            for member in bundle:
                parts = member.name.split("/")
                if (
                    len(parts) != 5
                    or parts[:2] != ["package", "vendor"]
                    or parts[3] not in ("bin", "codex-path")
                    or not member.isfile()
                    or not re.fullmatch(r"[a-zA-Z0-9_-]+(?:\.exe|\.dll)?", parts[4])
                ):
                    continue
                target = files / parts[4]
                with bundle.extractfile(member) as src, target.open("xb") as dest:
                    shutil.copyfileobj(src, dest)
                target.chmod(0o700)
        if not (files / exe).is_file():
            raise ProtocolError("安装包内缺少 Codex")
        files.rename(final)
    return str(final / exe)


def codex(folder, work, progress, on_url, stopped):
    path = install(folder, progress)
    home = folder / "account"
    home.mkdir(mode=0o700, exist_ok=True)
    agent = Agent("codex", [path, "app-server"], work)
    agent.codex_home = str(home)
    env = agent.environment()
    env["PATH"] = str(Path(path).parent) + os.pathsep + env.get("PATH", "")

    def run(args, seconds):
        return subprocess.run(
            [path, "login", *args],
            timeout=seconds,
            env=env,
            cwd=work,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).returncode

    if run(["status"], 15):
        progress("请在浏览器完成 ChatGPT 登录，然后回到此页。")
        with subprocess.Popen(
            [path, "login"],
            env=env,
            cwd=work,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ) as child:

            def read_url():
                for line in child.stdout:
                    match = re.search(
                        rb"https://auth[.]openai[.]com/oauth/authorize[?][!-~]+", line
                    )
                    if match:
                        on_url(match[0].decode("ascii"))

            threading.Thread(target=read_url, daemon=True).start()
            for _ in range(300):
                if child.poll() is not None:
                    break
                if stopped.wait(1):
                    break
            if child.poll() is None:
                child.kill()
            status = child.wait()
        if status or run(["status"], 15):
            raise ProtocolError("尚未完成 Codex 登录，请重试")
    return agent
