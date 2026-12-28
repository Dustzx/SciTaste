#!/usr/bin/python3 -I
"""Optional VS Code launcher. Relay validated text submissions to the owning app server."""

import json
import os
import signal
import socket
import stat
import struct
import subprocess
import sys
import threading
import uuid
from pathlib import Path


def endpoint(pid):
    directory = Path("/run/user") / str(os.getuid()) / "scitaste-steer"
    return directory / (str(pid) + ".sock")


def available(pid):
    path = endpoint(pid)
    try:
        for entry in (path.parent, path):
            st = entry.lstat()
            if st.st_uid != os.getuid() or st.st_mode & 0o077:
                return False
        return stat.S_ISSOCK(st.st_mode)
    except OSError:
        return False


def steer(pid, tid, turn, req, text, *, idle=False, cwd=None):
    if not available(pid):
        raise ValueError("电脑未接入跨端发送，已保留草稿")
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(12)
        client.connect(str(endpoint(pid)))
        client.sendall(
            json.dumps(
                ["continue" if idle else "steer", tid, turn, req, text, cwd], ensure_ascii=False
            ).encode()
            + b"\n"
        )
        with client.makefile("rb") as reader:
            ack = reader.readline(256).strip().decode("ascii")
            if not ack or str(uuid.UUID(ack)) != ack or (idle == (ack == turn)):
                raise ValueError("电脑未确认接收，请核对历史")
    return dict(id=tid, turn=ack, request=req, desktopSteered=not idle, desktopStarted=idle)


def relay(binary, args, env=None):
    child = subprocess.Popen(
        [str(binary), *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env
    )

    def stop(*_):
        if child.poll() is None:
            child.terminate()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    lock = threading.RLock()
    waiters = {}
    prefix = "scitaste-" + uuid.uuid4().hex + "-"

    def write(line):
        with lock:
            child.stdin.write(line)
            child.stdin.flush()

    import mobile_join

    output = threading.Lock()

    def emit(line):
        with output:
            sys.stdout.buffer.write(line)
            sys.stdout.buffer.flush()

    desktop = mobile_join.Desktop(emit)

    def stdin():
        try:
            with os.fdopen(os.dup(0), "rb") as src:
                for line in src:
                    if env is not None and b"account/" in line:
                        try:
                            auth = json.loads(line)
                        except ValueError:
                            auth = {}
                        if (
                            auth.get("method") in ("account/login/start", "account/logout")
                            and "id" in auth
                        ):
                            emit(
                                mobile_join.wire(
                                    dict(
                                        id=auth["id"],
                                        error=dict(
                                            code=-32000,
                                            message="当前账号由 SciTaste 管理，请在资源管理中登录、退出或设为默认，然后重新加载窗口。",
                                        ),
                                    )
                                )
                            )
                            continue
                    if b"threadId" in line:
                        try:
                            request = json.loads(line)
                            if desktop.request(request):
                                continue
                            if request.get("method") == "turn/start":
                                try:
                                    desktop.take_over(request, call)
                                except (OSError, ValueError, TypeError, KeyError, IndexError):
                                    desktop.error(request["id"])
                                    continue
                        except (ValueError, TypeError, AttributeError):
                            pass
                    write(line)
        finally:
            with lock:
                child.stdin.close()

    def call(method, params):
        key = prefix + uuid.uuid4().hex
        done = threading.Event()
        box = []
        waiters[key] = (done, box)
        try:
            write(
                json.dumps(dict(id=key, method=method, params=params), ensure_ascii=False).encode()
                + b"\n"
            )
            if not done.wait(2) or not box or box[0] is None:
                raise ValueError("unconfirmed")
            return box[0]
        finally:
            waiters.pop(key, None)

    def handle(conn):
        with conn:
            conn.settimeout(12)
            if (
                struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))[1]
                != os.getuid()
            ):
                return
            with conn.makefile("rb") as stream:
                op, tid, turn, req, text, cwd = json.loads(stream.readline(400000))
            if any(str(uuid.UUID(x)) != x for x in (tid, turn, req)):
                return
            if not isinstance(text, str) or not text.strip() or len(text) > 64000:
                return
            params = dict(
                threadId=tid, clientUserMessageId=req, input=[dict(type="text", text=text)]
            )
            if op == "steer":
                reply = call("turn/steer", dict(params, expectedTurnId=turn))
                if reply.get("turnId") != turn:
                    return
                ack = turn
            elif op == "continue":
                # Keep desktop input ordered during the final idle check. Never resume a second writer.
                with lock:
                    thread = call("thread/read", dict(threadId=tid, includeTurns=False))["thread"]
                    if thread["id"] != tid or not cwd or thread.get("cwd") != cwd:
                        return
                    if thread.get("status", {}).get("type") != "idle":
                        return
                    if call("thread/queue/list", dict(threadId=tid))["data"]:
                        return
                    pages = call(
                        "thread/turns/list",
                        dict(threadId=tid, itemsView="notLoaded", limit=1, sortDirection="desc"),
                    )["data"]
                    if (
                        not pages
                        or pages[0]["id"] != turn
                        or pages[0]["status"] not in ("completed", "failed", "interrupted")
                    ):
                        return
                    ack = call("turn/start", params)["turn"]["id"]
                    if not ack or ack == turn:
                        return
            else:
                return
            conn.sendall(ack.encode("ascii") + b"\n")

    def accept():
        while child.poll() is None:
            try:
                conn, _ = listener.accept()
                handle(conn)
            except (OSError, TypeError, ValueError, AttributeError, KeyError, IndexError):
                if listener.fileno() < 0:
                    return

    path = endpoint(child.pid)
    listener = socket.socket(socket.AF_UNIX)
    bound = False
    try:
        try:
            path.parent.mkdir(mode=0o700, exist_ok=True)
            st = path.parent.lstat()
            if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
                raise PermissionError()
            listener.bind(str(path))
            bound = True
            path.chmod(0o600)
            listener.listen(4)
            threading.Thread(target=accept, daemon=True).start()
        except OSError:
            pass  # desktop remains usable without steering
        threading.Thread(target=stdin, daemon=True).start()
        tag = prefix.encode()
        for line in child.stdout:
            if tag in line:
                msg = json.loads(line)
                key = msg.get("id")
                if isinstance(key, str) and key.startswith(prefix):
                    entry = waiters.get(key)
                    if entry:
                        entry[1].append(msg.get("result"))
                        entry[0].set()
                    continue
            if desktop.pending:
                try:
                    if desktop.response(json.loads(line)):
                        continue
                except (ValueError, TypeError, AttributeError):
                    pass
            emit(line)
    finally:
        listener.close()
        if bound:
            path.unlink(missing_ok=True)
        stop()
    return child.wait()


if __name__ == "__main__":
    binaries = list(
        (Path.home() / ".vscode/extensions").glob(
            "openai.chatgpt-*-linux-x64/bin/linux-x86_64/codex"
        )
    )
    binary = max(
        binaries, key=lambda b: tuple(int(x) for x in b.parents[2].name.split("-")[1].split("."))
    )
    args = sys.argv[1:]
    if "app-server" not in args:
        os.execv(binary, [str(binary), *args])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import linux_accounts

    try:
        env = linux_accounts.vscode_environment(binary)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit("SciTaste VS Code 启动失败，请检查默认账号和代理。" + str(exc))
    if ("--listen" in args and "stdio://" not in args) or any(
        x.startswith("--listen=") and x != "--listen=stdio://" for x in args
    ):
        os.execve(binary, [str(binary), *args], os.environ if env is None else env)
    sys.exit(relay(binary, args, env))
