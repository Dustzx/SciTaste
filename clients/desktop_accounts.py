"""Private desktop account snapshots. Local identity comparison and Codex JSON-RPC."""

import json
import os
import select
import sqlite3
import subprocess
import time
from contextlib import contextmanager
import linux_accounts as accounts


def aliases():
    accounts.private(accounts.ROOT.parent)
    accounts.private(accounts.ROOT, True)
    return [accounts.DEFAULT] + sorted(
        p.name
        for p in accounts.ROOT.iterdir()
        if accounts.NAME.fullmatch(p.name) and p.name != accounts.DEFAULT and p.is_dir()
    )


@contextmanager
def client(exe, env):
    proc = subprocess.Popen(
        [exe, "app-server", "--listen", "stdio://"],
        cwd=accounts.ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env=env,
        bufsize=0,
    )
    pending = bytearray()
    deadline = time.monotonic() + 26

    def send(message):
        proc.stdin.write((json.dumps(message) + "\n").encode())

    def call(n, method, **params):
        send(dict(id=n, method=method, params=params))
        while True:
            while b"\n" not in pending:
                left = deadline - time.monotonic()
                if left <= 0 or not select.select([proc.stdout], [], [], left)[0]:
                    raise TimeoutError()
                packet = os.read(proc.stdout.fileno(), 65536)
                if not packet or len(pending) > 4194304:
                    raise ValueError()
                pending.extend(packet)
            line, _, rest = pending.partition(b"\n")
            pending[:] = rest
            msg = json.loads(line)
            if msg.get("id") == n and "method" not in msg:
                if "error" in msg:
                    raise ValueError()
                return msg["result"]

    try:
        call(
            1,
            "initialize",
            clientInfo=dict(name="scitaste_desktop", version="1.0"),
            capabilities=dict(experimentalApi=True),
        )
        send(dict(method="initialized", params={}))
        yield call
    finally:
        proc.stdin.close()
        proc.stdout.close()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def windows(data):
    limits = (data.get("rateLimitsByLimitId") or {}).get("codex") or data.get("rateLimits") or {}
    result = []
    for slot in ("primary", "secondary"):
        row = limits.get(slot) or {}
        used = row.get("usedPercent")
        if type(used) not in (int, float) or not 0 <= used <= 100:
            continue
        mins = row.get("windowDurationMins")
        reset = row.get("resetsAt")
        result.append(
            (
                mins if type(mins) is int and mins > 0 else None,
                100 - used,
                reset if type(reset) is int and 0 < reset < 253402214400 else None,
            )
        )
    return result


def quota_identity(home, email):
    """An account ID may describe a team workspace. Require a matching member too."""
    if not email:
        return None
    auth = home / "auth.json"
    if auth.is_symlink():
        return None
    try:
        account_id = (json.loads(auth.read_bytes()).get("tokens") or {}).get("account_id")
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(account_id, str) or not account_id:
        return None
    # This tuple never leaves the workstation or enters cache files.
    return (account_id, email.strip().casefold())


def groups(rows):
    grouped = {}
    for row in rows:
        key = row.get("identity") or ("alias", row["name"], None)
        grouped.setdefault(key, []).append(row)
    return list(grouped.values())


def representative(group):
    return max(group, key=lambda r: (bool(r.get("windows")), r.get("checked") or 0))


def snapshot(name, proxy_ok):
    row = dict(name=name, state="状态未知", windows=[], error="", checked=None)
    try:
        exe = accounts.binary()
        home, _ = accounts.profile(name)
        env = accounts.environment(home, exe)
        row["state"] = accounts.status(exe, env)
        if row["state"] != "已登录":
            return row
        if not proxy_ok:
            row["error"] = "代理未通过检查，未请求额度"
            return row
        proxy = accounts.proxy_url()
        if proxy != proxy_ok:
            raise ValueError()
        accounts.share_chats(home)
        accounts.proxied(env)
        with client(exe, env) as call:
            path = home / "auth.json"
            before = path.stat().st_mtime_ns if path.exists() else None
            info = call(2, "account/read", refreshToken=False).get("account") or {}
            row["email"] = info.get("email") or ""
            row["plan"] = info.get("planType") or ""
            if before is not None and path.stat().st_mtime_ns == before:
                row["identity"] = quota_identity(home, row["email"])
            data = call(3, "account/rateLimits/read")
            if before is not None and path.stat().st_mtime_ns != before:
                latest = call(4, "account/read", refreshToken=False).get("account") or {}
                if latest.get("email") != row["email"] or quota_identity(
                    home, row["email"]
                ) != row.get("identity"):
                    row.pop("identity", None)
                    row.pop("email", None)
                    raise ValueError()
            row["windows"] = windows(data)
            row["checked"] = time.time()
            if not row["windows"]:
                row["error"] = "该账号未返回可用的额度窗口"
    except TimeoutError:
        row["error"] = "查询超时，请稍后刷新"
    except Exception:
        row["error"] = "无法读取账号或额度，请检查登录与代理"
    return row


def chats():
    uri = (accounts.SHARED / "state_5.sqlite").as_uri() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True, timeout=1)
    try:
        return db.execute("""SELECT id, coalesce(nullif(name,''),nullif(title,''),'未命名对话'),
            cwd,updated_at FROM threads WHERE archived=0 AND (has_user_event=1 OR length(title)>0 OR length(name)>0)
            AND source IN ('cli','vscode','appServer') ORDER BY updated_at DESC LIMIT 200""").fetchall()
    finally:
        db.close()
