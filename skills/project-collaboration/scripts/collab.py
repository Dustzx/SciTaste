#!/usr/bin/env python3
"""Local versioned handoffs. No chat access, model calls, job control or source mutation."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat()


def encoded(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(v):
    return hashlib.sha256(v.encode()).hexdigest()


def identity(v):
    if not isinstance(v, str) or not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,120}", v):
        raise ValueError("Invalid identity")
    return v


def local(root, name):
    p = Path(name)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError("Use project-relative paths")
    p = (root / p).resolve()
    if root not in p.parents:
        raise ValueError("Path outside project")
    return p


def bind(root, spec):
    if "section" in spec and "pointer" in spec:
        raise ValueError("Choose one source selector")
    p = local(root, spec["path"])
    text = p.read_text()
    whole = digest(text)
    if spec.get("section") is not None:
        lines = text.splitlines(keepends=True)
        heading = spec["section"]
        matches = [i for i, entry_value in enumerate(lines) if entry_value.rstrip() == heading]
        if len(matches) != 1 or not heading.startswith("#"):
            raise ValueError("Section missing or ambiguous")
        start = matches[0]
        level = len(heading) - len(heading.lstrip("#"))
        end = len(lines)
        for n in range(start + 1, len(lines)):
            m = re.match(r"^(#{1,6}) ", lines[n])
            if m and len(m[1]) <= level:
                end = n
                break
        text = "".join(lines[start:end])
    elif spec.get("pointer") is not None:
        value = json.loads(text)
        pointer = spec["pointer"]
        if pointer and not pointer.startswith("/"):
            raise ValueError("Invalid JSON pointer")
        for key in pointer.split("/")[1:]:
            key = key.replace("~1", "/").replace("~0", "~")
            value = value[int(key)] if isinstance(value, list) else value[key]
        text = encoded(value)
    return {
        **{k: spec[k] for k in ["path", "section", "pointer"] if k in spec},
        "sha256": digest(text),
        "file_sha256": whole,
    }


def atomic(path, text):
    fd, name = tempfile.mkstemp(prefix=".collab-", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


class Store:
    def __init__(self, root, store="platform/collaboration"):
        self.root = Path(root).resolve()
        self.dir = local(self.root, store)
        self.config = json.loads((self.dir / "config.json").read_text())
        if Path(self.config["root"]).resolve() != self.root:
            raise ValueError("Project binding changed")
        self.db = self.dir / "ledger.sqlite"

    @contextmanager
    def transaction(self):
        con = sqlite3.connect(self.db, timeout=20)
        con.row_factory = sqlite3.Row
        try:
            con.execute("BEGIN IMMEDIATE")
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def owner(self, con, lane, owner):
        identity(lane)
        identity(owner)
        if lane not in self.config["lanes"]:
            raise ValueError("Unknown lane")
        row = con.execute("SELECT owner FROM lanes WHERE lane=?", (lane,)).fetchone()
        if not row or row["owner"] != owner:
            raise ValueError("Join your own lane first; cannot impersonate its owner")

    def current(self, con, topic):
        row = con.execute(
            "SELECT * FROM revisions WHERE topic=? ORDER BY revision DESC LIMIT 1", (topic,)
        ).fetchone()
        return dict(row) if row else None

    def stale(self, con, row, seen=None):
        seen = set(seen or [])
        if row["topic"] in seen:
            return ["dependency cycle"]
        seen.add(row["topic"])
        payload = json.loads(row["payload"])
        issues = []
        issues += [
            "changes_requested:" + r["lane"]
            for r in con.execute(
                "SELECT lane FROM acknowledgements WHERE topic=? AND revision=? AND disposition='changes_requested'",
                (row["topic"], row["revision"]),
            )
        ]
        for ref in payload["refs"]:
            try:
                current = bind(self.root, ref)
                if current["sha256"] != ref["sha256"]:
                    issues.append("source_changed:" + ref["path"])
            except (OSError, ValueError, KeyError, TypeError, IndexError):
                issues.append("source_unavailable:" + ref["path"])
        for b in payload.get("basis", []):
            base = self.current(con, b["topic"])
            if not base or base["revision"] != b["revision"]:
                issues.append("basis_changed:" + b["topic"])
            elif self.stale(con, base, seen):
                issues.append("basis_stale:" + b["topic"])
        return sorted(set(issues))

    def snapshot(self, con, lane=None):
        lanes = {r["lane"]: dict(r) for r in con.execute("SELECT * FROM lanes")}
        topics = []
        for r in con.execute(
            "SELECT a.* FROM revisions a JOIN (SELECT topic,MAX(revision) n FROM revisions GROUP BY topic) b ON a.topic=b.topic AND a.revision=b.n ORDER BY a.topic"
        ):
            row = dict(r)
            p = json.loads(row.pop("payload"))
            acks = [
                dict(a)
                for a in con.execute(
                    "SELECT lane,disposition,created_at FROM acknowledgements WHERE topic=? AND revision=?",
                    (r["topic"], r["revision"]),
                )
            ]
            issues = self.stale(con, r)
            accepted = {a["lane"] for a in acks}
            unread = [entry_value for entry_value in p["recipients"] if entry_value not in accepted]
            topics.append(
                {
                    **row,
                    **p,
                    "issues": issues,
                    "receipts": acks,
                    "unread_by": unread,
                    "relevant": lane is None or lane == r["lane"] or lane in p["recipients"],
                }
            )
        return dict(
            schema_version=1,
            project_id=self.config["project_id"],
            checked_at=now(),
            lanes=[
                dict(
                    lane=entry_value,
                    **{k: v for k, v in lanes.get(entry_value, {}).items() if k != "lane"},
                )
                for entry_value in self.config["lanes"]
            ],
            topics=topics,
            claims=[dict(r) for r in con.execute("SELECT * FROM claims WHERE released_at IS NULL")],
            boundary="Only cooperating clients use guards. Unread is not adoption; no chat injection or execution authority.",
        )

    def export(self):
        # Serialize read + replacement with writers so an older exporter cannot replace a newer brief.
        with self.transaction() as con:
            s = self.snapshot(con)
            lines = [
                "# 跨窗口协作摘要",
                "",
                f"项目：{s['project_id']} · 核查：{s['checked_at']}",
                "",
                "这是版本化交接投影；原计划、原状态和原证据仍是事实源。",
                "",
            ]
            lines += ["## 窗口角色", ""] + [
                f"- {entry_value['lane']}：{entry_value.get('owner', '尚未接入；不能宣称已读')}"
                for entry_value in s["lanes"]
            ]
            for t in s["topics"]:
                lines += [
                    "",
                    f"## {t['topic']} · r{t['revision']} · {t['kind']}",
                    "",
                    t["title"],
                    "",
                    t["summary"],
                    "",
                    f"发布角色：{t['lane']}；待签收：{', '.join(t['unread_by']) or '无'}",
                    f"需重审：{', '.join(t['issues']) or '未检测到绑定来源变化'}",
                ]
                lines += [f"- 验收：{a}" for a in t.get("acceptance", [])]
                lines += [
                    f"- 来源：{r['path']} {r.get('section', r.get('pointer', '全文'))} · SHA {r['sha256']}"
                    for r in t["refs"]
                ]
                lines += [
                    f"- 回执：{r['lane']} {r['disposition']}（只针对当前 r{t['revision']}）"
                    for r in t["receipts"]
                ]
                lines += ["", f"下一动作：{t.get('next_action', '待来源角色明确')}"]
            lines += ["", "## 文件认领", ""] + [
                f"- {c['task']} / {c['lane']}：{c['paths']}" for c in s["claims"]
            ]
            lines += [
                "",
                "原始来源变更只会触发待重审，不自动改写需求或启动工作。旧聊天需实际接入和签收。",
                "",
            ]
            atomic(self.dir / "BRIEF.md", "\n".join(lines))
            atomic(self.dir / "snapshot.json", json.dumps(s, ensure_ascii=False, indent=2) + "\n")
        return s


def initialize(root, store, project_id, lanes):
    root = Path(root).resolve()
    directory = local(root, store)
    directory.mkdir(parents=True, exist_ok=True)
    config = dict(
        schema_version=1,
        project_id=identity(project_id),
        root=str(root),
        lanes=[identity(entry_value) for entry_value in lanes],
        authority_lane=lanes[0],
    )
    if len(set(lanes)) != len(lanes) or len(lanes) < 2:
        raise ValueError("Distinct lanes required")
    with (directory / "config.json").open("x") as f:
        f.write(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    con = sqlite3.connect(directory / "ledger.sqlite")
    con.executescript("""CREATE TABLE lanes(lane TEXT PRIMARY KEY,owner TEXT NOT NULL,joined_at TEXT NOT NULL);
    CREATE TABLE revisions(topic TEXT NOT NULL,revision INTEGER NOT NULL,lane TEXT NOT NULL,owner TEXT NOT NULL,kind TEXT NOT NULL,payload TEXT NOT NULL,created_at TEXT NOT NULL,PRIMARY KEY(topic,revision));
    CREATE TABLE acknowledgements(topic TEXT NOT NULL,revision INTEGER NOT NULL,lane TEXT NOT NULL,owner TEXT NOT NULL,disposition TEXT NOT NULL,created_at TEXT NOT NULL,PRIMARY KEY(topic,revision,lane));
    CREATE TABLE claims(task TEXT PRIMARY KEY,lane TEXT NOT NULL,owner TEXT NOT NULL,paths TEXT NOT NULL,base_sha TEXT NOT NULL,basis TEXT NOT NULL,created_at TEXT NOT NULL,released_at TEXT,release_note TEXT);
    """)
    con.commit()
    con.close()
    return Store(root, store)


def execute(s, a):
    if a.command in ["check", "refresh"]:
        return s.export()
    if a.command in ["inbox", "show"]:
        snapshot = s.export()
        if a.command == "show":
            row = next((r for r in snapshot["topics"] if r["topic"] == a.topic), None)
            if row is None:
                raise ValueError("Unknown topic")
            return row
        if a.lane not in s.config["lanes"]:
            raise ValueError("Unknown lane")

        def brief(t):
            return {
                k: t[k]
                for k in [
                    "topic",
                    "revision",
                    "kind",
                    "title",
                    "issues",
                    "unread_by",
                    "receipts",
                    "next_action",
                ]
                if k in t
            }

        incoming = [t for t in snapshot["topics"] if a.lane in t["recipients"]]
        return dict(
            project_id=snapshot["project_id"],
            checked_at=snapshot["checked_at"],
            lane=a.lane,
            action_required=[
                {
                    **brief(t),
                    "summary": t["summary"],
                    "acceptance": t.get("acceptance", []),
                    "basis": t.get("basis", []),
                    "source_paths": [r["path"] for r in t["refs"]],
                }
                for t in incoming
                if a.lane in t["unread_by"] or t["issues"]
            ],
            current_needs=[brief(t) for t in incoming if t["kind"] == "need"],
            outgoing=[brief(t) for t in snapshot["topics"] if t["lane"] == a.lane],
            boundary="Reading an inbox does not acknowledge, adopt or clear source changes. Use show to inspect full current payload.",
        )
    if a.command == "bind":
        return bind(
            s.root,
            dict(
                path=a.path,
                **({"section": a.section} if a.section else {}),
                **({"pointer": a.pointer} if a.pointer is not None else {}),
            ),
        )
    with s.transaction() as con:
        if a.command == "join":
            if a.lane not in s.config["lanes"]:
                raise ValueError("Unknown lane")
            identity(a.owner)
            r = con.execute("SELECT owner FROM lanes WHERE lane=?", (a.lane,)).fetchone()
            if r and r["owner"] != a.owner:
                raise ValueError("Lane already owned; no timeout takeover")
            con.execute("INSERT OR IGNORE INTO lanes VALUES(?,?,?)", (a.lane, a.owner, now()))
            result = dict(joined=True, lane=a.lane, owner=a.owner)
        else:
            s.owner(con, a.lane, a.owner)
            if a.command == "publish":
                p = json.loads(Path(a.file).read_text())
                topic = identity(p["topic"])
                r = s.current(con, topic)
                if set(p) - {
                    "topic",
                    "kind",
                    "title",
                    "summary",
                    "recipients",
                    "basis",
                    "refs",
                    "acceptance",
                    "next_action",
                }:
                    raise ValueError("Unknown handoff fields")
                if (r["revision"] if r else 0) != a.expected:
                    raise ValueError("Revision conflict; re-read and merge")
                if r and r["lane"] != a.lane:
                    raise ValueError("Only original lane may revise a topic")
                kind = p["kind"]
                if kind not in ["need", "proposal", "finding", "delivery", "decision"]:
                    raise ValueError("Invalid kind")
                if kind in ["need", "decision"] and a.lane != s.config["authority_lane"]:
                    raise ValueError(
                        "Authority lane must publish requirements/decisions; use proposal"
                    )
                if not isinstance(p.get("summary"), str) or not 1 <= len(p["summary"]) <= 2400:
                    raise ValueError("Summary must be concise")
                if not isinstance(p.get("title"), str) or not 1 <= len(p["title"]) <= 180:
                    raise ValueError("Title required")
                recipients = p.get("recipients", [])
                if not recipients or any(
                    entry_value not in s.config["lanes"] or entry_value == a.lane
                    for entry_value in recipients
                ):
                    raise ValueError("Specify other recipient lanes")
                if not isinstance(p.get("refs"), list) or not p["refs"]:
                    raise ValueError("Bound source refs required")
                for ref in p["refs"]:
                    if bind(s.root, ref)["sha256"] != ref.get("sha256"):
                        raise ValueError("Source changed before publish")
                for b in p.get("basis", []):
                    base = s.current(con, b["topic"])
                    if not base or base["revision"] != b["revision"] or s.stale(con, base):
                        raise ValueError("Dependency not current")
                    if b["topic"] == topic:
                        raise ValueError("Self dependency")
                if len(encoded(p)) > 24576:
                    raise ValueError("Handoff too large; reference original artifacts")
                rev = a.expected + 1
                con.execute(
                    "INSERT INTO revisions VALUES(?,?,?,?,?,?,?)",
                    (topic, rev, a.lane, a.owner, kind, encoded(p), now()),
                )
                result = dict(topic=topic, revision=rev, published=True)
            elif a.command == "ack":
                r = s.current(con, a.topic)
                if not r or r["revision"] != a.revision:
                    raise ValueError("Acknowledge exact current revision")
                p = json.loads(r["payload"])
                if a.lane not in p["recipients"]:
                    raise ValueError("Not addressed to this lane")
                if s.stale(con, r):
                    raise ValueError("Source/dependency stale; request a revised handoff")
                con.execute(
                    "INSERT OR REPLACE INTO acknowledgements VALUES(?,?,?,?,?,?)",
                    (a.topic, a.revision, a.lane, a.owner, a.disposition, now()),
                )
                result = dict(
                    acknowledged=True, topic=a.topic, revision=a.revision, disposition=a.disposition
                )
            elif a.command == "claim":
                paths = [str(local(s.root, p).relative_to(s.root)) for p in a.paths]
                identity(a.task)
                basis = json.loads(Path(a.basis).read_text()) if a.basis else []
                for b in basis:
                    row = s.current(con, b["topic"])
                    if not row or row["revision"] != b["revision"] or s.stale(con, row):
                        raise ValueError("Claim basis stale")
                for r in con.execute("SELECT * FROM claims WHERE released_at IS NULL"):
                    if any(
                        x == y or x.startswith(y + "/") or y.startswith(x + "/")
                        for x in paths
                        for y in json.loads(r["paths"])
                    ):
                        raise ValueError("Write scope already claimed: " + r["task"])
                shas = {
                    p: digest(local(s.root, p).read_text()) if local(s.root, p).is_file() else None
                    for p in paths
                }
                con.execute(
                    "INSERT INTO claims(task,lane,owner,paths,base_sha,basis,created_at) VALUES(?,?,?,?,?,?,?)",
                    (a.task, a.lane, a.owner, encoded(paths), encoded(shas), encoded(basis), now()),
                )
                result = dict(claimed=True, task=a.task)
            elif a.command == "guard":
                r = con.execute(
                    "SELECT * FROM claims WHERE task=? AND lane=? AND owner=? AND released_at IS NULL",
                    (a.task, a.lane, a.owner),
                ).fetchone()
                if not r:
                    raise ValueError("No owned active claim")
                for b in json.loads(r["basis"]):
                    row = s.current(con, b["topic"])
                    if not row or row["revision"] != b["revision"] or s.stale(con, row):
                        raise ValueError("Claim basis changed; replan before integration")
                for p, h in json.loads(r["base_sha"]).items():
                    current = (
                        digest(local(s.root, p).read_text()) if local(s.root, p).is_file() else None
                    )
                    if current != h:
                        raise ValueError("Claimed file changed; compare and merge: " + p)
                result = dict(guard_passed=True, task=a.task)
            elif a.command == "release":
                r = con.execute(
                    "SELECT * FROM claims WHERE task=? AND lane=? AND owner=? AND released_at IS NULL",
                    (a.task, a.lane, a.owner),
                ).fetchone()
                if not r or not a.note.strip():
                    raise ValueError("Owned claim and disposition note required")
                con.execute(
                    "UPDATE claims SET released_at=?,release_note=? WHERE task=?",
                    (now(), a.note, a.task),
                )
                result = dict(released=True, task=a.task)
            elif a.command == "handoff":
                identity(a.to_owner)
                if not a.note.strip():
                    raise ValueError("Handoff reason required")
                if con.execute(
                    "SELECT 1 FROM claims WHERE lane=? AND released_at IS NULL", (a.lane,)
                ).fetchone():
                    raise ValueError("Resolve active claims before owner handoff")
                con.execute(
                    "UPDATE lanes SET owner=?,joined_at=? WHERE lane=?", (a.to_owner, now(), a.lane)
                )
                result = dict(owner_transferred=True, lane=a.lane, to_owner=a.to_owner, note=a.note)
    s.export()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--store", default="platform/collaboration")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init")
    p.add_argument("--project-id", required=True)
    p.add_argument("--lanes", nargs="+", required=True)
    for name in ["check", "refresh"]:
        sub.add_parser(name)
    p = sub.add_parser("inbox")
    p.add_argument("--lane", required=True)
    p = sub.add_parser("show")
    p.add_argument("--topic", required=True)
    p = sub.add_parser("bind")
    p.add_argument("--path", required=True)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--section")
    g.add_argument("--pointer")
    for name in ["join", "publish", "ack", "claim", "guard", "release", "handoff"]:
        p = sub.add_parser(name)
        p.add_argument("--lane", required=True)
        p.add_argument("--owner", default=os.getenv("CODEX_THREAD_ID"))
        if name == "publish":
            p.add_argument("--file", required=True)
            p.add_argument("--expected", required=True, type=int)
        if name == "ack":
            p.add_argument("--topic", required=True)
            p.add_argument("--revision", type=int, required=True)
            p.add_argument(
                "--disposition", required=True, choices=["seen", "adopted", "changes_requested"]
            )
        if name in ["claim", "guard", "release"]:
            p.add_argument("--task", required=True)
        if name == "claim":
            p.add_argument("--paths", nargs="+", required=True)
            p.add_argument("--basis")
        if name == "release":
            p.add_argument("--note", required=True)
        if name == "handoff":
            p.add_argument("--to-owner", required=True)
            p.add_argument("--note", required=True)
    a = parser.parse_args()
    try:
        s = (
            initialize(a.root, a.store, a.project_id, a.lanes)
            if a.command == "init"
            else Store(a.root, a.store)
        )
        result = s.export() if a.command == "init" else execute(s, a)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, TypeError, IndexError, sqlite3.Error) as exc:
        print(json.dumps(dict(error=str(exc)), ensure_ascii=False))
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
