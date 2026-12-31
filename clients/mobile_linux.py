"""Read Linux Codex lifecycle metadata. Read lifecycle metadata only; no process control."""

import datetime
import json
from functools import lru_cache
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

HOME = Path.home() / ".codex"
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
ROLLOUT = re.compile(
    r"rollout-\d{4}-\d\d-\d\dT\d\d-\d\d-\d\d-(" + UUID + r")(?:_(" + UUID + r"))?\.jsonl"
)


def writers(exclude_pid, home=HOME, proc=Path("/proc"), with_pid=False):
    """Only open writable rollouts held by this user's other Codex processes."""
    prefix = str(home / "sessions") + "/"
    for proc_id in os.listdir(proc):
        if not proc_id.isdigit() or int(proc_id) == exclude_pid:
            continue
        root = proc / proc_id
        try:
            if root.stat().st_uid != os.getuid() or (root / "comm").read_text().strip() != "codex":
                continue
            if Path(os.readlink(root / "exe")).name not in ("codex", "codex (deleted)"):
                continue
            numbers = os.listdir(root / "fd")
        except OSError:
            continue
        for number in numbers:
            try:
                fd = root / "fd" / number
                path = os.readlink(fd)
                if not path.startswith(prefix):
                    continue
                match = ROLLOUT.fullmatch(Path(path).name)
                if not match:
                    continue
                info = (root / "fdinfo" / number).read_text()
                flags = re.search(r"^flags:\s+(\d+)", info, re.M)
                if not flags or int(flags[1], 8) & os.O_ACCMODE not in (os.O_WRONLY, os.O_RDWR):
                    continue
                if not os.path.samefile(fd, path):
                    continue
                public, session = match.groups()
                row = (public, session or public, path)
                yield (*row, int(proc_id)) if with_pid else row
            except OSError:
                continue


# Some legacy threads have no turn-index row. Read only event headers from
# a bounded tail; never treat a tool call, file mtime or an open tab as a start.
EVENT = re.compile(
    rb'^\{"timestamp":"([^"]+)",(?:"ordinal":\d+,)?"type":"event_msg","payload":\{"type":"(task_started|task_complete|turn_aborted|task_failed|shutdown_complete)"'
)


@lru_cache(maxsize=128)
def lifecycle(path, inode, size, mtime_ns, expected=None):
    limit = 8 * 1024 * 1024
    with open(path, "rb") as stream:
        if size > limit:
            stream.seek(size - limit)
            stream.readline(limit)
        data = stream.read(limit)
    if not data.endswith(b"\n"):
        return None
    for line in reversed(data.splitlines()):
        event = EVENT.match(line)
        if not event:
            continue
        if event[2] != b"task_started":
            return None
        if expected and json.loads(line)["payload"].get("turn_id") != expected:
            return None
        stamp = datetime.datetime.fromisoformat(event[1].decode().replace("Z", "+00:00"))
        if stamp.tzinfo:
            return int(stamp.timestamp())
    return None


def unindexed(public, session, path, expected=None):
    try:
        f = Path(path)
        m = ROLLOUT.fullmatch(f.name)
        if (
            not m
            or m[1] != public
            or (m[2] or public) != session
            or HOME / "sessions" not in f.resolve().parents
        ):
            return None
        st = f.stat()
        return lifecycle(path, st.st_ino, st.st_size, st.st_mtime_ns, expected)
    except (OSError, ValueError, OverflowError):
        return None


def unfinished(files, db):
    # Scoped rollouts use the first UUID for the UI and the second for turn history.
    live = {}
    for public, session, path in files:
        row = db.execute(
            "SELECT status,started_at,completed_at FROM thread_turns "
            "WHERE thread_id=? ORDER BY rollout_ordinal DESC LIMIT 1",
            (session,),
        ).fetchone()
        if row and row[0] == "inProgress" and row[2] is None:
            live[public] = (path, row[1] or 0)
        elif row is None:
            start = unindexed(public, session, path)
            if start is not None:
                live[public] = (path, start)
    return live


def desktop_threads(client):
    files = [f for f in writers(client.proc.pid) if not client.jobs.get(f[0], {}).get("running")]
    if not files:
        return []
    uri = (HOME / "thread_history_1.sqlite").as_uri() + "?mode=ro"
    if (HOME / "thread_history_1.sqlite").exists():
        with closing(sqlite3.connect(uri, uri=True, timeout=0.15)) as db:
            live = unfinished(files, db)
    else:
        live = {
            k: (path, start) for k, s, path in files if (start := unindexed(k, s, path)) is not None
        }
    # Resolve public names and visibility through the authenticated App Server.
    ids = list(live)
    rows = []
    for start in range(0, len(ids), 50):
        batch = ids[start : start + 50]
        result = client.call(
            "thread/list",
            dict(
                includedThreadIds=batch,
                limit=50,
                useStateDbOnly=True,
                archived=False,
                sourceKinds=["cli", "vscode", "appServer"],
            ),
        )
        for t in result["data"]:
            tid = t["id"]
            if tid not in batch or t.get("path") != live[tid][0]:
                continue
            entry = client.summary(t)
            entry.update(
                mobile=False, state="running", activity="Linux 会话进行中", updated=live[tid][1]
            )
            rows.append(entry)
    return rows


def owner_turn(files, thread_id, turn_id):
    """Require a single open writer and the same latest unfinished turn."""
    owned = [row for row in files if row[0] == thread_id]
    matches = [row[1] for row in owned]
    if len(matches) != 1 or not turn_id:
        return False
    uri = (HOME / "thread_history_1.sqlite").as_uri() + "?mode=ro"
    if not (HOME / "thread_history_1.sqlite").exists():
        return unindexed(*owned[0], expected=turn_id) is not None
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=0.2)) as db:
            row = db.execute(
                "SELECT turn_id,status,completed_at FROM thread_turns WHERE thread_id=? "
                "ORDER BY rollout_ordinal DESC LIMIT 1",
                (matches[0],),
            ).fetchone()
            if row is None:
                return unindexed(*owned[0], expected=turn_id) is not None
            return row == (turn_id, "inProgress", None)
    except sqlite3.Error:
        return False


def steer_owner(exclude_pid, tid, turn, idle=False):
    import desktop_steer

    files = [f for f in writers(exclude_pid, HOME, with_pid=True) if f[0] == tid]
    if len(files) != 1 or len(files[0]) != 4 or not desktop_steer.available(files[0][3]):
        return None
    if not idle and not owner_turn([files[0][:3]], tid, turn):
        return None
    return files[0][3]
