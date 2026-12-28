"""Desktop-only transcript parsing and app-server transport."""

import collections
import json
import os
import queue
import re
import secrets
import uuid
from pathlib import Path
import mobile_agents as agents


def policy(mode, turn=False):
    if mode != "manual":
        raise ValueError("Unsupported mode")
    config = dict(approvalPolicy="on-request")
    if turn:
        config["sandboxPolicy"] = dict(type="readOnly")
    else:
        config["sandbox"] = "read-only"
    return config


def atomic(path, s):
    temp = path.with_name("." + path.name + "." + secrets.token_hex(6))
    with temp.open("x") as f:
        os.chmod(temp, 0o600)
        f.write(s)
    temp.replace(path)


def preview(command):
    # Avoid sending script bodies, obvious credential arguments or raw terminal output.
    value = str(command or "").splitlines()
    line = value[0] if value else ""
    if re.search(
        r"(?i)(authorization|bearer |api[_-]?key|password|passwd|token|secret|sshpass|--auth|private.key|://[^/ ]+@|[a-z0-9_-]{36,})",
        line,
    ):
        return "命令含敏感参数，已隐藏"
    return line[:900] + (" …" if len(value) > 1 or len(line) > 900 else "")


def detail(item):
    kind = item.get("type")
    if kind in agents.TYPES:
        return agents.detail(item)
    if kind == "reasoning":
        # Only the public summary field is eligible for display.
        text = "\n".join(x for x in (item.get("summary") or []) if isinstance(x, str))
        label = "思考摘要"
    elif kind == "agentMessage" and item.get("phase") == "commentary":
        label = "进度"
        text = item.get("text") or ""
    elif kind == "commandExecution":
        label = {
            "completed": "已完成",
            "failed": "失败",
            "declined": "已拒绝",
            "inProgress": "执行中",
        }.get(item.get("status"), "命令")
        if isinstance(item.get("exitCode"), int):
            label += " · 退出码 " + str(item["exitCode"])
        text = preview(item.get("command"))
    elif kind == "webSearch":
        label = "搜索"
        text = item.get("query") or ""
    elif kind == "fileChange":
        label = "文件变更"
        text = "、".join(Path(x["path"]).name for x in item.get("changes", []) if x.get("path"))
    else:
        return None
    if text.strip():
        return dict(label=label, text=text[:1200], command=kind == "commandExecution")


def public_trace(items):
    # Bound command noise separately so a long run cannot evict public notes.
    rows = []
    notes = commands = omitted = 0
    for item in reversed(items):
        if item.get("questions"):
            continue
        value = detail(item)
        if not value:
            continue
        note = value["label"] in ("进度", "思考摘要")
        if notes >= 96 if note else commands >= 32:
            omitted += 1
            continue
        if note:
            notes += 1
        else:
            commands += 1
        rows.append(value)
    trace = dict(details=rows[::-1], omitted=omitted)
    team = {}
    for item in items:
        if item.get("type") in agents.TYPES:
            agents.collect(team, item)
    if team:
        trace["agents"] = agents.public(team, False)
    return trace


def track(job, item):
    if item.get("type") in agents.TYPES:
        agents.collect(job.setdefault("_team", {}), item)
    value = detail(item)
    if not value:
        return
    ident = item.get("id")
    records = job["details"]
    if ident:
        for n, old in enumerate(records):
            if old.get("id") == ident:
                records[n] = dict(value, id=ident)
                return
    records.append(dict(value, id=ident))
    if len(records) > 32:
        records.pop(0)
        job["omitted"] += 1


def ask_group(item, blocking=False):
    questions = []
    for n, q in enumerate(item.get("questions") or []):
        title = q.get("title") or q.get("question")
        if not title:
            continue
        options = [v if isinstance(v, str) else v["label"] for v in q.get("options") or []]
        questions.append(
            dict(
                title=title,
                options=options,
                secret=bool(q.get("isSecret")),
                id=q.get("id") if blocking else n,
            )
        )
    if questions:
        return dict(key=secrets.token_hex(16), questions=questions, blocking=blocking)


QUESTION_REPLY = "<send_user_message_question_reply>"


def qa_text(lines):
    if len(lines) == 1:
        return lines[0]
    return "\n\n".join(f"{i}. {value}" for i, value in enumerate(lines, 1))


def qa_items(items):
    """Preserve question groups and public answers without exposing transport markup."""
    seen = {}
    for item in items:
        if item.get("type") == "agentMessage" and item.get("questions"):
            ask = ask_group(item)
            if not ask:
                continue
            ident = item.get("id", "")
            if ident:
                seen[ident] = ask["questions"]
            yield dict(
                type="qaRow",
                role="assistant",
                qa="question",
                qaId=ident,
                text=qa_text([q["title"] for q in ask["questions"]]),
            )
            continue
        if item.get("type") != "userMessage":
            yield item
            continue
        raw = "\n".join(
            c.get("text") or "" for c in item.get("content", []) if c.get("type") == "text"
        ).strip()
        if not raw.startswith(QUESTION_REPLY):
            yield item
            continue
        try:
            entries = json.loads(
                raw[len(QUESTION_REPLY) :].rsplit("</send_user_message_question_reply>", 1)[0]
            )
        except ValueError:
            continue
        if not isinstance(entries, list):
            continue
        blocks = collections.OrderedDict()
        for e in entries:
            if not isinstance(e, dict) or not isinstance(e.get("answer"), str):
                continue
            ident = ""
            index = None
            try:
                key = json.loads(e.get("questionItemId", ""))
                if isinstance(key, list) and len(key) == 3 and isinstance(key[1], str):
                    ident, index = key[1:]
            except (TypeError, ValueError):
                pass
            group = seen.get(ident, [])
            question = next((q for q in group if q["id"] == index), {})
            title = e.get("question")
            hidden = (
                e.get("isSecret")
                or question.get("secret")
                or (not question and any(q["secret"] for q in group))
            )
            blocks.setdefault(ident, []).append(
                (title if isinstance(title, str) else "", "已隐藏" if hidden else e["answer"])
            )
        for ident, pairs in blocks.items():
            titles = [q for q, a in pairs if q]
            if titles and ident not in seen:
                yield dict(
                    type="qaRow", role="assistant", qa="question", qaId=ident, text=qa_text(titles)
                )
            yield dict(
                type="qaRow",
                role="user",
                qa="answer",
                qaId=ident,
                text=qa_text([a for q, a in pairs]),
            )


def ordered_turn(turn, active, paged=False):
    """Keep public output preceding a steer beside the prompt that produced it."""
    groups = []
    group = []
    seen = False
    for item in qa_items(turn.get("items", [])):
        if item.get("type") == "userMessage":
            text = "\n".join(
                x.get("text") or "[附件]"
                for x in item.get("content", [])
                if x.get("type") in ("text", "image", "localImage")
            )
            if text and not text.startswith(
                ("<environment_context>", "# AGENTS.md", "<send_user_message_question_reply>")
            ):
                if seen:
                    groups.append(group)
                    group = []
                seen = True
        group.append(item)
    rows = []
    for segment in groups:
        visible = _history_group([dict(turn, items=segment, status="interrupted")], None)
        reply = any(x["role"] == "assistant" and not x.get("qa") for x in visible)
        for row in visible:
            if row["role"] == "details":
                if not reply:
                    notes = [
                        x
                        for x in row["details"]
                        if not x.get("command") and x.get("label") in ("进度", "思考摘要")
                    ]
                    if notes:
                        rows.append(dict(role="partial", text=notes[-1]["text"]))
            elif row.get("qa"):
                rows.append(row)
            elif row["role"] == "assistant":
                rows.append(dict(role="partial", text=row["text"]))
            else:
                rows.append(row)
    if paged:
        group = [
            i
            for i in group
            if i.get("type") in ("qaRow", "userMessage")
            or (i.get("type") == "agentMessage" and i.get("phase") != "commentary")
        ]
    tail = _history_group([dict(turn, items=group)], active)
    if paged and turn["id"] != active and turn.get("status") != "inProgress":
        i = next(
            (n for n, x in enumerate(tail) if x["role"] == "assistant" and not x.get("qa")),
            len(tail),
        )
        tail.insert(i, dict(role="trace", turn=turn["id"]))
    return rows + tail


def _history_group(turns, active):
    groups = []
    for turn in turns[-40:]:
        user = []
        answers = []
        trace = dict(details=[], omitted=0)
        for item in turn.get("items", []):
            typ = item.get("type")
            if typ == "userMessage":
                txt = "\n".join(
                    v.get("text") or "[附件]"
                    for v in item.get("content", [])
                    if v.get("type") in ("text", "image", "localImage")
                )
                if txt and not txt.startswith(
                    ("<environment_context>", "# AGENTS.md", "<send_user_message_question_reply>")
                ):
                    user.append(dict(role="user", text=txt[:16000]))
            elif typ == "qaRow":
                answers.append(
                    dict(
                        role=item["role"],
                        text=item["text"],
                        qa=item["qa"],
                        qaId=item["qaId"],
                        turn=turn.get("id", ""),
                    )
                )
            elif typ == "agentMessage" and item.get("phase") != "commentary" and item.get("text"):
                answers.append(dict(role="assistant", text=item["text"][-32000:]))
            else:
                track(trace, item)
        if active and turn.get("id") == active:
            groups.append(user + [a for a in answers if a.get("qa")])
            continue
        if (
            turn.get("status") == "completed"
            and answers
            and answers[-1]["role"] == "assistant"
            and not answers[-1].get("qa")
        ):
            answers[-1]["forkTurn"] = turn["id"]
        team = trace.pop("_team", {})
        if team:
            trace["agents"] = agents.public(team, False)
        if trace["details"]:
            answers.insert(0, dict(role="details", **trace))
        groups.append(user + answers)
    return bounded_rows(groups)


def bounded_rows(groups):
    out = []
    size = 0
    for group in reversed(groups):
        for row in reversed(group):
            size += len(json.dumps(row, ensure_ascii=False).encode())
            if size > 480000 or len(out) >= 120:
                return out[::-1]
            out.append(row)
    return out[::-1]


def live_child(client, tid, cwd, turn, selected):
    # lastTurnId rejects unfinished turns. Fork the current snapshot and verify
    # the exact inherited tail before ever starting a new turn on the child.
    child = client.call("thread/fork", dict(threadId=tid, excludeTurns=True, cwd=cwd, **selected))[
        "thread"
    ]
    cid = child.get("id")
    if not cid or cid == tid or child.get("forkedFromId") != tid or child.get("cwd") != cwd:
        raise ValueError("无法核实分支来源或工作目录，未发送")
    try:
        rows = client.call(
            "thread/turns/list",
            dict(threadId=cid, limit=1, sortDirection="desc", itemsView="notLoaded"),
        )["data"]
        if (
            not rows
            or rows[0]["id"] != turn
            or rows[0]["status"] not in ("interrupted", "completed")
            or (child.get("status") or {}).get("type") == "active"
        ):
            raise ValueError("分支快照轮次已变化，未发送，请刷新")
    except Exception:
        try:
            client.call("thread/unsubscribe", dict(threadId=cid))
        except Exception:
            pass
        raise
    return child


class RPC:
    def send(self, obj):
        with self.io:
            self.proc.stdin.write((json.dumps(obj, ensure_ascii=False) + "\n").encode())
            self.proc.stdin.flush()

    def call(self, method, params):
        i = str(uuid.uuid4())
        q = queue.Queue()
        self.waiting[i] = q
        try:
            self.send(dict(id=i, method=method, params=params))
            msg = q.get(timeout=45)
            if "error" in msg:
                raise ValueError(method + " " + str(msg["error"].get("message", ""))[:180])
            return msg["result"]
        finally:
            self.waiting.pop(i, None)

    def listen(self):
        try:
            for line in self.proc.stdout:
                try:
                    msg = json.loads(line)
                    if "method" not in msg:
                        q = self.waiting.get(msg.get("id"))
                        if q:
                            q.put(msg)
                    else:
                        with self.events:
                            self.event(msg)
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
        finally:
            for q in list(self.waiting.values()):
                q.put({"error": {"message": "app server stopped"}})
