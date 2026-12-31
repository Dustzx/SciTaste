"""Only lifecycle metadata from the selected parent turn. Never project agent prompts or results."""

import re

TYPES = ("subAgentActivity", "collabAgentToolCall")
STATES = {
    "started": "running",
    "pendingInit": "starting",
    "running": "running",
    "inProgress": "running",
    "completed": "completed",
    "failed": "failed",
    "errored": "failed",
    "error": "failed",
    "interrupted": "stopped",
    "cancelled": "stopped",
    "shutdown": "stopped",
    "closed": "stopped",
    "notFound": "unknown",
    "interacted": "unknown",
}
LABELS = {
    "starting": "启动中",
    "running": "运行中",
    "completed": "已完成",
    "failed": "失败",
    "stopped": "已停止",
    "unknown": "待同步",
}
ACTIVITY = {
    "commandExecution": "执行命令",
    "fileChange": "修改文件",
    "webSearch": "搜索中",
    "reasoning": "思考中",
    "imageView": "查看图片",
    "agentMessage": "撰写回复",
    "sleep": "等待中",
    "mcpToolCall": "调用工具",
    "collabAgentToolCall": "协调任务",
}


def events(item):
    if item.get("type") == "subAgentActivity":
        yield item.get("agentThreadId"), item.get("kind"), item.get("agentPath")
    elif item.get("type") == "collabAgentToolCall":
        states = item.get("agentsStates")
        if not isinstance(states, dict):
            states = {}
        ids = item.get("receiverThreadIds")
        recipients = [i for i in ids if isinstance(i, str)] if isinstance(ids, list) else []
        for key in dict.fromkeys(recipients + list(states)):
            info = states.get(key)
            value = info.get("status") if isinstance(info, dict) else None
            if not value and item.get("tool") == "spawnAgent":
                value = "failed" if item.get("status") == "failed" else "pendingInit"
            yield key, value, None


def collect(team, item):
    for key, kind, path in events(item):
        if path == "/root":
            continue
        if not isinstance(key, str) or not key or len(key) > 128 or not isinstance(kind, str):
            continue
        if key not in team and len(team) >= 48:
            continue
        old = team.get(key, {})
        name = old.get("name", "协作者 " + str(len(team) + 1))
        if isinstance(path, str) and re.fullmatch(r"/root(?:/[\w-]{1,48})+", path):
            name = path[6:][-64:]
        state = STATES.get(kind, "unknown")
        if state == "unknown" and old:
            state = old["state"]
        if state == "starting" and old.get("state") == "running":
            state = "running"
        team[key] = dict(name=name, state=state)


def public(team, live):
    rows = []
    for agent in team.values():
        state = agent["state"]
        if not live and state in ("starting", "running"):
            state = "unknown"
        row = dict(name=agent["name"], state=state, label=LABELS[state])
        if state == "running" and agent.get("activity"):
            row["activity"] = agent["activity"]
        rows.append(row)
    return rows


def detail(item):
    team = {}
    collect(team, item)
    if not team:
        return None
    text = "、".join(row["name"] + " · " + row["label"] for row in public(team, True))
    return dict(label="子智能体", text=text[:1200], command=False)


def indexed_team(db, session, turn):
    # Parent item links scope the lookup. Only examine child turns in this root turn.
    team = {}
    sql = """SELECT item_type,json_extract(item_json,'$.agentThreadId'),json_extract(item_json,'$.kind'),
       json_extract(item_json,'$.agentPath'),json_extract(item_json,'$.tool'),json_extract(item_json,'$.status'),
       json_extract(item_json,'$.receiverThreadIds'),
       (SELECT json_group_object(key,json_extract(value,'$.status')) FROM json_each(item_json,'$.agentsStates'))
       FROM thread_items WHERE thread_id=? AND turn_id=? AND item_type IN ('subAgentActivity','collabAgentToolCall')
       ORDER BY rollout_ordinal DESC LIMIT 512"""
    import json

    for typ, key, kind, path, tool, status, ids, states in reversed(
        db.execute(sql, (session, turn)).fetchall()
    ):
        collect(
            team,
            dict(
                type=typ,
                agentThreadId=key,
                kind=kind,
                agentPath=path,
                tool=tool,
                status=status,
                receiverThreadIds=json.loads(ids or "[]"),
                agentsStates={k: dict(status=v) for k, v in json.loads(states or "{}").items()},
            ),
        )
    team.pop(session, None)
    if not team:
        return team
    root = db.execute(
        "SELECT root_turn_id FROM thread_turns WHERE thread_id=? AND turn_id=?", (session, turn)
    ).fetchone()
    if not root:
        return team
    for child, agent in team.items():
        if child == session:
            continue
        row = db.execute(
            """SELECT turn_id,status,completed_at,root_turn_id FROM thread_turns
            WHERE thread_id=? ORDER BY rollout_ordinal DESC LIMIT 1""",
            (child,),
        ).fetchone()
        if not row or row[3] != (root[0] or turn):
            continue
        state = STATES.get(row[1], "unknown")
        if state == "running" and row[2] is None:
            if agent["state"] in ("failed", "completed", "stopped"):
                continue
            last = db.execute(
                """SELECT item_type,completed_at_ms FROM thread_items WHERE thread_id=? AND turn_id=?
                ORDER BY rollout_ordinal DESC LIMIT 1""",
                (child, row[0]),
            ).fetchone()
            if last and last[0] in ACTIVITY:
                agent["activity"] = ("最近 · " if last[1] is not None else "") + ACTIVITY[last[0]]
            agent["state"] = "running"
        elif state in ("completed", "failed", "stopped"):
            agent["state"] = state
    return team
