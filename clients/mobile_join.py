"""Same-user VS Code views of a live phone turn. The phone keeps the sole subscription."""

import json
import os
import queue
import socket
import stat
import struct
import threading
import time
import uuid
from pathlib import Path

READS = {"thread/read", "thread/turns/list", "thread/items/list", "thread/items/read"}


def endpoint():
    return Path("/run/user") / str(os.getuid()) / "scitaste-steer" / "mobile.sock"


def private(path):
    st = path.lstat()
    return st.st_uid == os.getuid() and not st.st_mode & 0o077


def local(sock):
    return (
        struct.unpack("3i", sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))[1]
        == os.getuid()
    )


def wire(msg):
    return (json.dumps(msg, ensure_ascii=False) + "\n").encode()


def publish(client, msg):
    if "id" in msg:
        return
    params = msg.get("params") or {}
    tid = params.get("threadId")
    if not tid or not msg["method"].startswith(("turn/", "item/", "thread/")):
        return
    for events, conn in getattr(client, "viewers", {}).get(tid, {}).items():
        try:
            events.put_nowait(msg)
        except queue.Full:
            try:
                conn.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def serve(api, conn):
    with conn:
        if not local(conn):
            return
        conn.settimeout(12)
        with conn.makefile("rb") as src:
            first = json.loads(src.readline(65536))
            p = first["params"]
            tid = p["threadId"]
            if first["method"] != "thread/resume" or str(uuid.UUID(tid)) != tid or p.get("history"):
                return
            events = queue.Queue(256)
            with api.LOCK:
                root = api.rpc
                if root is None:
                    return
                job = root.jobs.get(tid)
                if not job or not job.get("running") or not job.get("turn"):
                    return
                client = root.clients.get(job.get("account"), root)
                if tid not in client.loaded:
                    return
                turn = job["turn"]
                with client.events:
                    client.viewers.setdefault(tid, {})[events] = conn
            try:
                # Never apply desktop model, directory, approval or sandbox overrides.
                args = {k: p[k] for k in ("threadId", "excludeTurns", "initialTurnsPage") if k in p}
                result = client.call("thread/resume", args)
                thread = result["thread"]
                if thread["id"] != tid or thread["status"]["type"] != "active":
                    return
                if p.get("path") and p["path"] != thread.get("path"):
                    return
                if root.jobs.get(tid) is not job or not job["running"] or job["turn"] != turn:
                    return
                conn.sendall(wire(dict(id=first["id"], result=result)))

                def forward():
                    try:
                        while True:
                            msg = events.get()
                            if msg is None:
                                return
                            conn.sendall(wire(msg))
                            if (
                                msg.get("method") == "turn/completed"
                                and msg["params"]["turn"]["id"] == turn
                            ):
                                return
                    except (OSError, KeyError):
                        pass
                    finally:
                        try:
                            conn.shutdown(socket.SHUT_RDWR)
                        except OSError:
                            pass

                threading.Thread(target=forward, daemon=True).start()
                conn.settimeout(None)
                while line := src.readline(500000):
                    q = json.loads(line)
                    method = q["method"]
                    params = q["params"]
                    if params.get("threadId") != tid or "id" not in q:
                        return
                    try:
                        if method in READS:
                            answer = client.call(method, params)
                        elif method == "turn/steer":
                            inputs = params["input"]
                            if (
                                params.get("expectedTurnId") != turn
                                or len(inputs) != 1
                                or inputs[0].get("type") != "text"
                            ):
                                raise ValueError()
                            with api.LOCK:
                                client.follow_up(
                                    tid,
                                    dict(
                                        op="steer",
                                        request=params.get("clientUserMessageId")
                                        or str(uuid.uuid4()),
                                        target=job["request"],
                                        turn=turn,
                                        text=inputs[0]["text"],
                                    ),
                                )
                            answer = dict(turnId=turn)
                        else:
                            raise ValueError()
                        reply = dict(id=q["id"], result=answer)
                    except (ValueError, KeyError, queue.Empty):
                        reply = dict(
                            id=q["id"],
                            error=dict(
                                code=-32000,
                                message="请在手机核对当前轮次和待处理请求，仅支持同轮纯文字补充",
                            ),
                        )
                    events.put_nowait(reply)
            finally:
                with client.events:
                    watchers = client.viewers[tid]
                    watchers.pop(events, None)
                    if not watchers:
                        client.viewers.pop(tid, None)
                try:
                    events.put_nowait(None)
                except queue.Full:
                    pass


def listen(api, path=None):
    path = path or endpoint()
    path.parent.mkdir(mode=0o700, exist_ok=True)
    if not private(path.parent) or path.parent.is_symlink():
        raise PermissionError()
    listener = socket.socket(socket.AF_UNIX)
    if path.exists():
        if not private(path) or not stat.S_ISSOCK(path.lstat().st_mode):
            raise PermissionError()
        with socket.socket(socket.AF_UNIX) as probe:
            try:
                probe.connect(str(path))
            except ConnectionRefusedError:
                path.unlink()
            else:
                raise OSError("mobile listener already running")
    listener.bind(str(path))
    path.chmod(0o600)
    listener.listen(8)

    def handle(conn):
        try:
            serve(api, conn)
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            IndexError,
            queue.Empty,
            queue.Full,
        ):
            pass

    def accept():
        while True:
            try:
                conn, _ = listener.accept()
            except OSError:
                return
            threading.Thread(target=handle, args=(conn,), daemon=True).start()

    threading.Thread(target=accept, daemon=True).start()
    return listener


class Desktop:
    """Keep ordinary desktop RPCs on the native server. Join only on writer conflict."""

    def __init__(self, emit, path=None):
        self.emit = emit
        self.path = path or endpoint()
        self.pending = {}
        self.finished = {}
        self.views = {}
        self.guard = threading.RLock()

    def take_over(self, q, call):
        # Only a new explicit desktop send can acquire a writer after observation.
        p = q.get("params") or {}
        tid = p.get("threadId")
        if q.get("method") != "turn/start" or not tid:
            return
        with self.guard:
            done = self.finished.get(tid)
        if not done:
            return
        last, cwd, when = done
        time.sleep(max(0, when + 2.25 - time.monotonic()))
        args = dict(
            threadId=tid,
            excludeTurns=True,
            cwd=cwd,
            initialTurnsPage=dict(limit=1, sortDirection="desc", itemsView="notLoaded"),
        )
        reply = call("thread/resume", args)
        t = reply["thread"]
        turns = reply["initialTurnsPage"]["data"]
        if (
            t["id"] != tid
            or t["cwd"] != cwd
            or t["status"]["type"] != "idle"
            or not turns
            or turns[0]["id"] != last
            or turns[0]["status"] not in ("completed", "interrupted", "failed")
        ):
            if t["id"] == tid and t["status"]["type"] == "idle":
                call("thread/unsubscribe", dict(threadId=tid))
            raise ValueError("thread changed")
        with self.guard:
            self.finished.pop(tid, None)

    def request(self, q):
        if "id" not in q:
            return False
        method = q.get("method")
        p = q.get("params") or {}
        tid = p.get("threadId")
        if not tid:
            return False
        with self.guard:
            if method == "thread/unsubscribe":
                self.finished.pop(tid, None)
            view = self.views.get(tid)
            if view:
                sock, pending = view
                if method == "thread/unsubscribe":
                    self.views.pop(tid)
                    try:
                        sock.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                    self.emit(wire(dict(id=q["id"], result=dict(status="unsubscribed"))))
                    return True
                if method in READS or method == "turn/steer":
                    pending.add(q["id"])
                    try:
                        sock.sendall(wire(q))
                    except OSError:
                        pending.discard(q["id"])
                        self.error(q["id"])
                    return True
                if method in (
                    "turn/start",
                    "turn/interrupt",
                    "thread/rollback",
                    "thread/compact/start",
                ):
                    self.error(q["id"])
                    return True
            if method == "thread/resume" and not p.get("history"):
                self.pending[q["id"]] = q
        return False

    def error(self, key):
        self.emit(
            wire(
                dict(
                    id=key,
                    error=dict(
                        code=-32000,
                        message="手机任务正在执行或已切换，请刷新原会话。运行中仅支持纯文字补充，审批和停止请在手机操作。",
                    ),
                )
            )
        )

    def response(self, msg):
        if "id" not in msg or "method" in msg:
            return False
        with self.guard:
            q = self.pending.pop(msg["id"], None)
        if not q:
            return False
        if "result" in msg:
            with self.guard:
                self.finished.pop(q["params"]["threadId"], None)
            return False
        if "active writer" not in str(msg.get("error", "")):
            return False
        threading.Thread(target=self.join, args=(q, msg), daemon=True).start()
        return True

    def join(self, q, failure):
        tid = q["params"]["threadId"]
        pending = set()
        attached = False
        with socket.socket(socket.AF_UNIX) as sock:
            try:
                if not private(self.path.parent) or not private(self.path):
                    return
                sock.settimeout(10)
                sock.connect(str(self.path))
                if not local(sock):
                    return
                sock.sendall(wire(q))
                with sock.makefile("rb") as src:
                    raw = src.readline()
                    reply = json.loads(raw)
                    if reply["id"] != q["id"] or reply["result"]["thread"]["id"] != tid:
                        return
                    sock.settimeout(None)
                    with self.guard:
                        old = self.views.get(tid)
                        self.views[tid] = (sock, pending)
                        attached = True
                        if old:
                            try:
                                old[0].shutdown(socket.SHUT_RDWR)
                            except OSError:
                                pass
                        self.emit(raw)
                    for raw in src:
                        msg = json.loads(raw)
                        with self.guard:
                            if self.views.get(tid, (None,))[0] is not sock:
                                break
                            if "id" in msg:
                                pending.discard(msg["id"])
                            if msg.get("method") == "turn/completed":
                                self.views.pop(tid)
                                self.finished[tid] = (
                                    msg["params"]["turn"]["id"],
                                    reply["result"]["thread"]["cwd"],
                                    time.monotonic(),
                                )
                            self.emit(raw)
            except (OSError, ValueError, KeyError, TypeError):
                pass
            finally:
                with self.guard:
                    if not attached:
                        self.emit(wire(failure))
                    if self.views.get(tid, (None,))[0] is sock:
                        self.views.pop(tid)
                    for key in pending:
                        self.error(key)
