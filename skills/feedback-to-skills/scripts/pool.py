#!/usr/bin/env python3
"""Private feedback records; counts are screening aids, never update authority."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

STATES = {
    "recorded",
    "collecting",
    "covered",
    "ready",
    "applied_pending_validation",
    "validated",
    "superseded",
    "not_applicable",
}
REQUIRED = {
    "id",
    "recorded_at",
    "incident_id",
    "cluster",
    "context",
    "title",
    "feedback_type",
    "sources",
    "observed_behavior",
    "verification",
    "expected_behavior",
    "cause_hypothesis",
    "scope",
    "non_applicable",
    "target_skills",
    "status",
    "rule_check",
    "update_ids",
    "outcome",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(row):
    if not isinstance(row, dict) or REQUIRED - row.keys():
        raise ValueError("Missing required feedback fields")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{1,95}", row["id"]):
        raise ValueError("Invalid id")
    for key in REQUIRED - {"sources", "target_skills", "rule_check", "update_ids", "outcome"}:
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError("Empty or invalid field: " + key)
    if (
        row["status"] not in STATES
        or row["feedback_type"] not in {"criticism", "preference", "question", "self_observation"}
        or row["verification"] not in {"user_reported", "artifact_verified", "hypothesis"}
    ):
        raise ValueError("Invalid state/type/verification")
    if (
        not isinstance(row["sources"], list)
        or not row["sources"]
        or any(
            not isinstance(s, dict)
            or not s.get("kind")
            or not s.get("locator")
            or not s.get("quote")
            for s in row["sources"]
        )
    ):
        raise ValueError("Sources need kind, locator and quote")
    if "sync_policy" in row and (
        row["sync_policy"] != "scitaste_direct"
        or row["feedback_type"] not in {"preference", "criticism"}
        or row["verification"] == "hypothesis"
        or not row["target_skills"]
    ):
        raise ValueError("Direct sync requires an explicit request and a target skill")
    for key in ["target_skills", "update_ids"]:
        if not isinstance(row[key], list) or any(not isinstance(v, str) for v in row[key]):
            raise ValueError("Invalid list: " + key)
    for key in ["rule_check", "outcome"]:
        if not isinstance(row[key], dict) or not row[key].get("state"):
            raise ValueError("Invalid object: " + key)


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def put(pool, row, expected):
    validate(row)
    path = pool / "entries" / (row["id"] + ".json")
    old = path.read_bytes() if path.exists() else None
    if old is not None:
        if digest(old) != expected:
            raise ValueError("Existing entry requires matching --expected-sha; reread and merge")
        prior = json.loads(old)
        if prior["incident_id"] != row["incident_id"] and not row.get("identity_correction_reason"):
            raise ValueError("Changing incident identity requires identity_correction_reason")
        if any(s not in row["sources"] for s in prior["sources"]):
            raise ValueError("Preserve prior sources; add a correction instead of deleting")
        atomic_write(pool / "history" / row["id"] / (digest(old) + ".json"), old)
    elif expected:
        raise ValueError("Expected existing entry does not exist")
    data = (json.dumps(row, ensure_ascii=False, indent=2) + "\n").encode()
    atomic_write(path, data)
    return {"id": row["id"], "path": str(path), "sha256": digest(data)}


def report(pool, cluster=None, write=False):
    rows = []
    for path in sorted((pool / "entries").glob("*.json")):
        row = json.loads(path.read_text())
        validate(row)
        if cluster is None or row["cluster"] == cluster:
            rows.append(row)
    groups = {}
    for row in rows:
        groups.setdefault(row["cluster"], []).append(row)
    result = []
    for key, group in sorted(groups.items()):
        usable = [
            r
            for r in group
            if r["status"] not in {"superseded", "not_applicable"}
            and r["feedback_type"] in {"criticism", "preference"}
            and r["verification"] != "hypothesis"
        ]
        # A single incident can count toward at most one scenario, even if split into records.
        contexts = {}
        for row in usable:
            contexts.setdefault(row["incident_id"], row["context"])
        pending = [r["id"] for r in usable if r["status"] in {"recorded", "collecting", "ready"}]
        direct = [
            r["id"]
            for r in usable
            if r.get("sync_policy") == "scitaste_direct"
            and r["status"] in {"recorded", "collecting", "ready", "applied_pending_validation"}
        ]
        result.append(
            {
                "cluster": key,
                "direct_sync_ids": direct,
                "entries": len(group),
                "independent_incidents": len(contexts),
                "contexts": len(set(contexts.values())),
                "pending_ids": pending,
                "threshold_met": len(contexts) >= 3 and len(set(contexts.values())) >= 2,
                "needs_rule_review": bool(direct)
                or (bool(pending) and len(contexts) >= 3 and len(set(contexts.values())) >= 2),
            }
        )
    if write:
        if cluster:
            raise ValueError("Write index requires full pool, without --cluster")
        lines = [
            "# 用户反馈经验池",
            "",
            "记录助手行为与用户纠正。与项目实验/科研经验台账分开、通过来源关联。",
            "",
            "同一机制出现三次独立事件、覆盖两个场景后审查规则缺口。"
            "立即落实当前纠正。计数不能证明根因或授权改动。",
            "",
            "## 聚类初筛",
            "",
            "| 候选机制 | 独立事件 | 场景 | 待处理 | 初筛 |",
            "|---|---:|---:|---:|---|",
        ]
        for g in result:
            lines.append(
                "| {} | {} | {} | {} | {} |".format(
                    g["cluster"],
                    g["independent_incidents"],
                    g["contexts"],
                    len(set(g["pending_ids"] + g["direct_sync_ids"])),
                    "当轮同步或验证 " + "、".join(g["direct_sync_ids"])
                    if g["direct_sync_ids"]
                    else "需审查规则"
                    if g["needs_rule_review"]
                    else "已有覆盖/继续积累",
                )
            )
        lines += ["", "## 原始反馈", "", "| 记录 | 问题 | 关联skill | 状态 |", "|---|---|---|---|"]
        for r in rows:
            title = r["title"].replace("|", "\\|").replace("\n", " ")
            lines.append(
                "| [{}](entries/{}.json) | {} | {} | {} |".format(
                    r["id"], r["id"], title, ", ".join(r["target_skills"]), r["status"]
                )
            )
        receipts = sorted((pool / "updates").glob("*/receipt.json"))
        if receipts:
            lines += ["", "## 更新回执", ""] + [
                f"- [{p.parent.name}]({p.relative_to(pool)})" for p in receipts
            ]
        lines += ["", "状态不是用户满意度。静态验证与真实使用效果分开记录。"]
        atomic_write(pool / "INDEX.md", ("\n".join(lines) + "\n").encode())
    return {"entries": len(rows), "groups": result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pool", type=Path, default=Path.home() / ".codex/experience-pool")
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("put")
    a.add_argument("--file", type=Path, required=True)
    a.add_argument("--expected-sha")
    a = sub.add_parser("report")
    a.add_argument("--cluster")
    a.add_argument("--write-index", action="store_true")
    args = p.parse_args()
    pool = args.pool.expanduser()
    pool.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(pool / ".lock", os.O_CREAT | os.O_RDWR, 0o600)
    try:
        with os.fdopen(fd, "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            result = (
                put(pool, json.loads(args.file.read_text()), args.expected_sha)
                if args.command == "put"
                else report(pool, args.cluster, args.write_index)
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError) as exc:
        p.exit(2, str(exc) + "\n")


if __name__ == "__main__":
    main()
