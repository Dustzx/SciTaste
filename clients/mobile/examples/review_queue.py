"""Example local extension: convert a ranking snapshot into a review checklist."""

import json
import sys


def shortlist(items):
    for row in items:
        if row["status"] not in ("征集中", "评审中") or not row["prs"]:
            continue
        yield {
            "proposal": row["id"],
            "title": row["title"],
            "target": row["target"],
            "votes": row["score"],
            "pull_requests": [p["url"] for p in row["prs"]],
            "checks": ["复现", "数据权限", "兼容性", "回归测试", "维护者审批"],
        }


if __name__ == "__main__":
    json.dump(
        list(shortlist(json.load(sys.stdin)["items"])), sys.stdout, ensure_ascii=False, indent=2
    )
    print()
