"""Reserve the native research suite for integration and changes that could affect it."""

import os
import subprocess


def needs_native(event: str, paths: list[bytes]) -> bool:
    # Fail closed for manual runs, main, empty diffs, and any unclassified path.
    if event != "pull_request" or not paths:
        return True
    return any(
        not path.startswith((b"clients/", b"site/", b"workspace/web/"))
        and path not in {b"README.md", b"README.zh-CN.md", b"CHANGELOG.md", b"workspace/README.md"}
        for path in paths
    )


if __name__ == "__main__":
    event = os.environ["GITHUB_EVENT_NAME"]
    base = os.environ.get("PR_BASE")
    paths = []
    if event == "pull_request" and base:
        # HEAD is the tested merge commit. Count both sides of moves across boundaries.
        diff = subprocess.check_output(
            ["git", "diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--"]
        )
        paths = diff.rstrip(b"\0").split(b"\0")
    native = needs_native(event, paths)
    print("Native research suite required" if native else "Client, site or presentation PR only")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"native={str(native).lower()}", file=output)
