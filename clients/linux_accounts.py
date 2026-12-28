#!/usr/bin/python3
"""SciTaste Linux account launcher. Never exchange credentials between profiles."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import socket
import ssl
import tempfile
import shlex
import shutil
from contextlib import contextmanager
import time

ROOT = Path(__file__).resolve().parent / ".local" / "linux-accounts"
EXT = Path.home() / ".vscode/extensions"
DEFAULT = "default"
SHARED = Path.home() / ".codex"
CHAT_PATHS = (
    "sessions",
    "archived_sessions",
    "attachments",
    "thread-writer-locks",
    "session_index.jsonl",
    "session_index.jsonl.lock",
    "rollout-migrations",
    ".sqlite-maintenance.lock",
)
NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,31}")


def private(path, create=False):
    if create:
        path.mkdir(mode=0o700, exist_ok=True)
    if (
        path.is_symlink()
        or not path.is_dir()
        or path.stat().st_uid != os.getuid()
        or path.stat().st_mode & 0o077
    ):
        raise ValueError(f"目录不存在或权限不安全，请检查 {path}")
    return path


def binary():
    def version(path):
        return tuple(map(int, re.findall(r"\d+", path.parents[2].name.split("-linux")[0])))

    choices = [
        p
        for p in EXT.glob("openai.chatgpt-*-linux-x64/bin/linux-x86_64/codex")
        if os.access(p, os.X_OK)
    ]
    if not choices:
        raise ValueError("未找到 VS Code Codex 扩展")
    return max(choices, key=version)


def selected_account():
    try:
        name = (ROOT / ".selected-chat-account").read_text().strip()
    except FileNotFoundError:
        return ""
    return name if NAME.fullmatch(name) and name != DEFAULT else ""


def selection_revision():
    try:
        st = (ROOT / ".selected-chat-account").stat()
    except FileNotFoundError:
        return "unset"
    return f"{st.st_ino}-{st.st_mtime_ns}"


def vscode_environment(exe):
    # The extension host may still carry the account from the original Code process.
    # A per-account launch lasts only until the next explicit desktop selection.
    revision = selection_revision()
    name = selected_account()
    if os.environ.get("SCITASTE_VSCODE_REVISION") == revision:
        name = os.environ.get("SCITASTE_VSCODE_PROFILE") or name
    if not name:
        if revision == "unset":
            return None
        raise ValueError("请在 SciTaste 重新选择默认账号")
    if name == DEFAULT:
        raise ValueError("请选择独立账号")
    home, _ = profile(name)
    env = environment(home, exe)
    # Retain the editor IPC and shell environment, never inherited account credentials.
    env.update({k: v for k, v in os.environ.items() if k.startswith(("VSCODE_", "ELECTRON_"))})
    proxied(env)
    if status(exe, env) != "已登录":
        raise ValueError("SciTaste 所选账号未登录，请在账号管理中切换")
    share_chats(home)
    if selection_revision() != revision:
        raise ValueError("默认账号刚刚改变，请重新加载窗口")
    return env


def seed_vscode(data):
    # Only seed new profiles after the workstation owner opts in.
    user = data / "User"
    if user.is_symlink():
        raise ValueError("请检查 VS Code 用户设置目录")
    user.mkdir(mode=0o700, exist_ok=True)
    try:
        with (user / "settings.json").open("x") as out:
            json.dump(
                {
                    "chatgpt.cliExecutable": str(
                        Path(__file__).resolve().with_name("desktop_steer.py")
                    )
                },
                out,
                indent=4,
            )
            out.write("\n")
    except FileExistsError:
        pass


def profile(name, create=False):
    if not NAME.fullmatch(name):
        raise ValueError("别名限 1–32 个字母、数字、下划线或连字符，首字符须为字母或数字")
    if name == DEFAULT:
        return SHARED, None
    base = private(ROOT / name, create)
    home = private(base / "codex", create)
    data = private(base / "vscode", create)
    if create and (ROOT / ".vscode-join").is_file():
        seed_vscode(data)
    config = home / "config.toml"
    for path in (config, home / "auth.json"):
        if path.is_symlink():
            raise ValueError("拒绝使用链接的账号文件")
    if create and not config.exists():
        with config.open("x") as out:
            out.write('cli_auth_credentials_store = "file"\n')
    if (
        not config.exists()
        or 'cli_auth_credentials_store = "file"' not in config.read_text().splitlines()
    ):
        raise ValueError("请检查该账号独立文件凭据配置")
    return home, data


def share_chats(home):
    if home == SHARED:
        return
    if not SHARED.is_dir():
        raise ValueError("找不到默认会话目录")
    if any(home.glob("state_*.sqlite")) or any(home.glob("thread_history_*.sqlite")):
        raise ValueError("该账号已有独立会话库，已保留原数据，请先核对")
    for item in CHAT_PATHS:
        path = home / item
        if path.is_symlink() and os.readlink(path) == str(SHARED / item):
            continue
        if path.is_symlink() or path.exists():
            raise ValueError(f"已有独立数据，未覆盖 {path}")
    # A dangling directory symlink otherwise fails the first thread/start.
    for item in (
        "sessions",
        "archived_sessions",
        "attachments",
        "thread-writer-locks",
        "rollout-migrations",
    ):
        (SHARED / item).mkdir(mode=0o700, exist_ok=True)
    for item in CHAT_PATHS:
        path = home / item
        if not path.is_symlink():
            path.symlink_to(SHARED / item)


def environment(home, exe):
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(
            ("CODEX_", "OPENAI_", "VSCODE_", "ELECTRON_", "CHATGPT_", "SCITASTE_VSCODE_")
        )
    }
    env["CODEX_HOME"] = str(home)
    env["CODEX_SQLITE_HOME"] = str(SHARED)
    env["PATH"] = str(exe.parent) + ":" + env.get("PATH", os.defpath)
    return env


def proxy_url():
    path = ROOT / ".proxy-port"
    if (
        path.is_symlink()
        or not path.is_file()
        or path.stat().st_uid != os.getuid()
        or path.stat().st_mode & 0o077
    ):
        raise ValueError("缺少安全的本地代理配置，已停止")
    port = path.read_text().strip()
    if not re.fullmatch("[1-9][0-9]{0,4}", port) or int(port) > 65535:
        raise ValueError("代理端口无效，已停止")
    return "http://127.0.0.1:" + port


def check_proxy(url):
    host = "auth.openai.com"
    try:
        with socket.create_connection(("127.0.0.1", int(url.rsplit(":", 1)[1])), timeout=7) as sock:
            sock.sendall(f"CONNECT {host}:443 HTTP/1.1\r\nHost: {host}:443\r\n\r\n".encode())
            header = b""
            while b"\r\n\r\n" not in header and len(header) < 8192:
                chunk = sock.recv(2048)
                if not chunk:
                    break
                header += chunk
            if not re.match(rb"HTTP/1\.[01] 200[ \r]", header) or not header.endswith(b"\r\n\r\n"):
                raise OSError("CONNECT failed")
            with ssl.create_default_context().wrap_socket(sock, server_hostname=host):
                pass
    except OSError as exc:
        raise ValueError("本地代理或授权站点 TLS 检查失败，已停止，不回退直连") from exc


def proxied(env):
    url = proxy_url()
    check_proxy(url)
    for key in list(env):
        if key.lower() in ("no_proxy", "http_proxy", "https_proxy", "all_proxy"):
            del env[key]
    for key in ("http_proxy", "https_proxy", "all_proxy", "no_proxy"):
        env[key] = env[key.upper()] = "localhost,127.0.0.1,::1" if key == "no_proxy" else url
    return url


def login(exe, env, device):
    proxy = proxied(env)
    print("已验证本地代理和授权站点 TLS。请仅在自动打开的代理窗口中授权。", flush=True)
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".auth-") as tmp:
        opener = Path(tmp) / "xdg-open"
        target = Path(tmp) / "request"
        opener.write_text(
            '#!/bin/sh\nprintf "%s" "$1" > '
            + shlex.quote(str(target))
            + ".part && mv "
            + shlex.quote(str(target))
            + ".part "
            + shlex.quote(str(target))
            + "\n"
        )
        opener.chmod(0o700)
        env.update(BROWSER=str(opener), PATH=tmp + ":" + env["PATH"])
        # Only the supervised browser receives the desktop session.
        for key in ("DISPLAY", "WAYLAND_DISPLAY", "DBUS_SESSION_BUS_ADDRESS"):
            env.pop(key, None)
        proc = subprocess.Popen(
            [exe, "login"] + (["--device-auth"] if device else []),
            env=env,
            stdout=None if device else subprocess.DEVNULL,
            stderr=None if device else subprocess.DEVNULL,
        )
        try:
            if device:
                url = "https://auth.openai.com/codex/device"
            else:
                deadline = time.monotonic() + 15
                while not target.exists():
                    if proc.poll() is not None:
                        return proc.returncode
                    if time.monotonic() > deadline:
                        raise ValueError("未收到授权地址，已停止")
                    time.sleep(0.05)
                url = target.read_text()
                target.unlink()
            return auth_browser(url, proxy, proc)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()


@contextmanager
def browser_profile():
    tmp = tempfile.mkdtemp(dir=ROOT, prefix=".browser-")
    try:
        yield tmp
    finally:
        # Chrome helper processes can still flush files after the main process exits.
        for attempt in range(10):
            time.sleep(0.2)
            try:
                shutil.rmtree(tmp)
                break
            except FileNotFoundError:
                if not os.path.exists(tmp):
                    break
            except OSError:
                if attempt == 9:
                    raise


def auth_browser(url, proxy, proc):
    if not url.startswith("https://auth.openai.com/"):
        raise ValueError("拒绝打开非预期授权地址")
    # A unique user-data directory prevents forwarding to an unproxied Chrome.
    with browser_profile() as tmp:
        cmd = [
            "/usr/bin/google-chrome",
            "--user-data-dir=" + tmp,
            "--proxy-server=" + proxy,
            "--disable-quic",
            "--no-first-run",
            "--no-default-browser-check",
            "--incognito",
            "--disable-background-networking",
            "--disable-sync",
            "--disable-extensions",
            url,
        ]
        browser = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            while proc.poll() is None:
                if browser.poll() is not None:
                    raise ValueError("代理授权窗口已关闭，登录中止")
                time.sleep(0.2)
            if proc.returncode:
                print("授权未完成，请查看窗口提示后关闭。", flush=True)
                browser.wait()
            return proc.returncode
        finally:
            if browser.poll() is None:
                browser.terminate()
                browser.wait()


def status(exe, env):
    result = subprocess.run(
        [exe, "login", "status"], env=env, capture_output=True, text=True, timeout=15
    )
    if result.returncode == 0:
        return "已登录"
    if "Not logged in" in result.stderr + result.stdout:
        return "未登录"
    raise ValueError("无法确认登录状态")


def desktop_auth(action, name):
    """GUI caller has confirmed logout. Never route a logout to another home."""
    if action not in ("login", "logout"):
        raise ValueError("不支持的账号操作")
    home, _ = profile(name, action == "login")
    exe = binary()
    env = environment(home, exe)
    before = status(exe, env)
    if action == "login":
        if before == "已登录":
            return 0
        rc = login(exe, env, False)
    else:
        if before == "未登录":
            return 0
        proxied(env)
        rc = subprocess.run([exe, "logout"], env=env, capture_output=True, timeout=30).returncode
    return rc or int(status(exe, env) != ("已登录" if action == "login" else "未登录"))


def run(action, name, exe, folder=None, device=False, thread=None):
    if name == DEFAULT and (action in ("add", "logout") or (action == "login" and not device)):
        raise ValueError("default 由原客户端管理，已保护其登录状态")
    if action == "add" and (ROOT / name).exists():
        raise ValueError("别名已存在，可使用 login 登录")
    home, data = profile(name, action in ("add", "login"))
    env = environment(home, exe)
    if action == "add":
        print("已创建", name)
        return 0
    if action in ("code", "cli", "resume"):
        proxied(env)
        share_chats(home)
    if action == "resume":
        if thread is not None:
            from uuid import UUID

            thread = str(UUID(thread))
        return subprocess.call([exe, "resume", thread or "--all"], env=env)
    if action == "code":
        args = ["/usr/bin/code", "--new-window"]
        if data:
            if name != selected_account():
                env.update(
                    SCITASTE_VSCODE_PROFILE=name, SCITASTE_VSCODE_REVISION=selection_revision()
                )
            args += [
                "--proxy-server=" + env["HTTPS_PROXY"],
                "--user-data-dir",
                str(data),
                "--extensions-dir",
                str(EXT),
            ]
        if folder:
            args.append(str(Path(folder).expanduser().resolve(strict=True)))
        return subprocess.call(args, env=env)
    if action == "cli":
        return subprocess.call([exe], env=env)
    if action == "login" and status(exe, env) == "已登录":
        print(name, "已登录，如需其他账号请使用新别名")
        return 0
    if action == "logout" and input(f"输入 {name} 确认退出该账号登录：") != name:
        return 1
    rc = login(exe, env, device) if action == "login" else subprocess.call([exe, action], env=env)
    if action == "login" and rc:
        print("登录未完成。请查看代理授权窗口的提示。")
    state = status(exe, env)
    print(name, state)
    return rc or int((state == "已登录") != (action == "login"))


def listing(exe):
    names = [DEFAULT] + sorted(p.name for p in ROOT.iterdir() if NAME.fullmatch(p.name))
    failed = False
    for name in names:
        try:
            state = status(exe, environment(profile(name)[0], exe))
        except (ValueError, OSError, subprocess.TimeoutExpired):
            state = "状态未知"
            failed = True
        print(f"{name:20} {state}")
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description="SciTaste Linux 多账号管理")
    sub = parser.add_subparsers(dest="action")
    sub.add_parser("check-proxy", help="验证代理隧道与授权站点证书")
    sub.add_parser("list", help="查看账号")
    for action, label in [
        ("add", "创建空配置"),
        ("login", "创建并登录"),
        ("logout", "退出登录"),
        ("code", "打开 VS Code"),
        ("cli", "打开 Codex"),
        ("resume", "切换账号并选择已有聊天"),
    ]:
        cmd = sub.add_parser(action, help=label)
        cmd.add_argument("name", nargs="?" if action == "code" else None)
        if action == "login":
            cmd.add_argument("--device", action="store_true", help="设备码登录")
        if action == "resume":
            cmd.add_argument("--thread", help="按原对话 UUID 接续")
        if action == "code":
            cmd.add_argument("folder", nargs="?")
    args = parser.parse_args()
    os.umask(0o077)
    private(ROOT.parent, True)
    private(ROOT, True)
    if args.action == "check-proxy":
        check_proxy(proxy_url())
        print("代理 CONNECT 和授权站点 TLS 验证通过")
        return 0
    exe = binary()
    if args.action == "list" or (not args.action and not sys.stdin.isatty()):
        return listing(exe)
    if args.action == "code" and not args.name:
        args.name = selected_account()
        if not args.name or status(exe, environment(profile(args.name)[0], exe)) != "已登录":
            raise ValueError("请先在 SciTaste 资源管理中选择已登录的默认账号")
    if args.action:
        return run(
            args.action,
            args.name,
            exe,
            getattr(args, "folder", None),
            getattr(args, "device", False),
            getattr(args, "thread", None),
        )
    while True:
        print("\nSciTaste · Linux Codex 账号")
        listing(exe)
        option = input(
            "1 添加或登录  2 打开 VS Code  3 打开 CLI  4 设备码登录  5 退出账号  6 切换账号继续聊天  0 关闭\n选择："
        )
        if option in ("0", ""):
            return 0
        if option not in ("1", "2", "3", "4", "5", "6"):
            continue
        name = input("账号别名（例如 work）：").strip()
        try:
            run(
                ["login", "code", "cli", "login", "logout", "resume"][int(option) - 1],
                name,
                exe,
                device=option == "4",
            )
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(error)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        sys.exit(130)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
