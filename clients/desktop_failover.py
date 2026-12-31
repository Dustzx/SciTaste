"""Check only the managed Codex relay belonging to this local VS Code host."""

import concurrent.futures
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
from contextlib import closing

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
import desktop_accounts as api
import desktop_steer
import linux_accounts as accounts
import mobile_linux


def children(pid):
    return [int(n) for n in Path(f"/proc/{pid}/task/{pid}/children").read_text().split()]


def owner(host):
    relays = []
    for pid in children(host):
        try:
            command = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
            if bytes(ROOT / "desktop_steer.py") not in command or b"app-server" not in command:
                continue
            relays.extend(children(pid))
        except FileNotFoundError:
            continue
    if len(relays) != 1 or not desktop_steer.available(relays[0]):
        return None
    pid = relays[0]
    env = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
    home = next((Path(os.fsdecode(x[11:])) for x in env if x.startswith(b"CODEX_HOME=")), None)
    if not home or home.parent.parent != accounts.ROOT or home.name != "codex":
        return None
    name = home.parent.name
    if name == accounts.DEFAULT or not accounts.NAME.fullmatch(name):
        return None
    return pid, name


def last_event(path):
    with open(path, "rb") as stream:
        size = stream.seek(0, 2)
        stream.seek(max(0, size - 1024 * 1024))
        tail = stream.read()
    if not tail.endswith(b"\n"):
        return {}
    for line in reversed(tail.splitlines()):
        if mobile_linux.EVENT.match(line):
            return json.loads(line)["payload"]
    return {}


def idle_failure(pid):
    files = [(i, s, p) for i, s, p, w in mobile_linux.writers(0, with_pid=True) if w == pid]
    uri = (accounts.SHARED / "thread_history_1.sqlite").as_uri() + "?mode=ro"
    failed = False
    fingerprint = []
    with closing(sqlite3.connect(uri, uri=True, timeout=0.3)) as db:
        for tid, session, path in files:
            row = db.execute(
                "SELECT turn_id,status,completed_at FROM thread_turns WHERE thread_id=? "
                "ORDER BY rollout_ordinal DESC LIMIT 1",
                (session,),
            ).fetchone()
            if not row or row[1] not in ("completed", "failed", "interrupted") or not row[2]:
                return None
            end = last_event(path)
            if (
                end.get("type") not in ("task_complete", "turn_aborted", "task_failed")
                or end.get("turn_id") != row[0]
            ):
                return None
            if (
                row[1] == "failed"
                and (end.get("error") or {}).get("codex_error_info") == "usage_limit_exceeded"
            ):
                failed = True
            fingerprint.append((tid, row[0], os.stat(path).st_mtime_ns))
    return sorted(fingerprint) if failed else None


def choose(rows, current, preferred, now):
    def usable(row):
        return (
            row.get("identity")
            and row.get("state") == "已登录"
            and row.get("windows")
            and 0 <= now - (row.get("checked") or 0) < 90
        )

    source = rows[current]
    if not usable(source) or not any(v == 0 and r and r > now for _, v, r in source["windows"]):
        return None
    choices = []
    for name, row in rows.items():
        if name == accounts.DEFAULT or not usable(row) or row["identity"] == source["identity"]:
            continue
        if any(v <= 0 or (r and r <= now) for _, v, r in row["windows"]):
            continue
        choices.append((name == preferred, min(v for _, v, r in row["windows"]), name))
    return max(choices)[2] if choices else None


def queues_empty(name, files):
    exe = accounts.binary()
    env = accounts.environment(accounts.profile(name)[0], exe)
    accounts.proxied(env)
    with api.client(exe, env) as call:
        for n, (tid, _, _) in enumerate(files, 2):
            if call(n, "thread/queue/list", threadId=tid)["data"] != []:
                return False
    return True


def stamp(name):
    return (accounts.profile(name)[0] / "auth.json").stat().st_mtime_ns


def check(host, confirm):
    initial = owner(host)
    if not initial:
        return "unmanaged"
    pid, current = initial
    files = idle_failure(pid)
    if not files:
        return "waiting"
    revision = accounts.selection_revision()
    preferred = accounts.selected_account()
    names = [name for name in api.aliases() if name != accounts.DEFAULT]
    if current not in names or len(names) < 2:
        return "unavailable"
    stamps = {}
    for name in names:
        try:
            stamps[name] = stamp(name)
        except OSError:
            continue
    proxy = accounts.proxy_url()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows = dict(zip(names, pool.map(lambda name: api.snapshot(name, proxy), names)))
    target = choose(rows, current, preferred, time.time())
    if not target:
        return "unavailable"
    before = stamps.get(current), stamps.get(target)
    if not confirm() or not queues_empty(current, files):
        return "deferred"
    if (
        owner(host) != initial
        or idle_failure(pid) != files
        or before != (stamp(current), stamp(target))
        or choose(rows, current, preferred, time.time()) != target
        or accounts.selection_revision() != revision
    ):
        return "changed"
    # Write the normal desktop selection only. Login files stay in their own homes.
    import desktop_chat

    desktop_chat.select(target)
    return "reload"


if __name__ == "__main__":

    def confirm():
        print("ready", flush=True)
        return sys.stdin.readline().strip() == "confirm"

    print(check(os.getppid(), confirm), flush=True)
