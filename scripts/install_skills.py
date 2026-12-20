#!/usr/bin/env python3
"""Install selected repository skills without a runtime, network call or host config edit."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = ".scitaste-install.json"
HOST_DIRS = {"codex": ".agents/skills", "claude": ".claude/skills", "cursor": ".cursor/skills"}
PRESETS = {
    "writing": ["research-writing-figures", "research-supplement", "research-report"],
    "research": ["research-paper-iteration", "research-report", "research-knowledge"],
    "runtime": [
        "experiment-autopilot",
        "gpu-resource-coordination",
        "research-progress-supervision",
    ],
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def catalogue(root: Path = ROOT) -> dict:
    rows = json.loads((root / "skills/catalog.json").read_text(encoding="utf-8"))["skills"]
    result = {}
    for row in rows:
        sid = row["id"]
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", sid) or sid in result:
            raise ValueError("Invalid or duplicate skill ID")
        base = (root / "skills" / sid).resolve()
        if (root / "skills").resolve() not in base.parents:
            raise ValueError("Skill directory escapes library")
        files = row["files"]
        if "SKILL.md" not in files or len(files) != len(set(files)):
            raise ValueError("Invalid declared file set: " + sid)
        for name in files:
            path = Path(name)
            source = base / path
            if path.is_absolute() or ".." in path.parts or base not in source.resolve().parents:
                raise ValueError("Unsafe source path: " + sid)
            if source.is_symlink() or not source.is_file():
                raise ValueError("Source file missing or symlinked: " + sid + "/" + name)
        result[sid] = row
    return result


def destination(args) -> Path:
    if args.dest:
        return args.dest.expanduser().resolve()
    if args.tool not in HOST_DIRS:
        raise ValueError("Custom tools require --dest <skills-directory>")
    base = Path.home() if args.user else args.project.expanduser().resolve()
    if not base.is_dir():
        raise ValueError("Project directory does not exist")
    return base / HOST_DIRS[args.tool]


def selected(args, rows: dict) -> list[str]:
    names = list(rows) if args.all else PRESETS[args.preset] if args.preset else args.skill
    if not names or set(names) - rows.keys():
        raise ValueError("Choose registered skill IDs; use 'list' to inspect them")
    return list(dict.fromkeys(names))


def installed_manifest(folder: Path) -> dict:
    if folder.is_symlink() or not folder.is_dir() or not (folder / MARKER).is_file():
        raise ValueError("Existing skill is not installer-managed: " + folder.name)
    manifest = json.loads((folder / MARKER).read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or manifest.get("skill_id") != folder.name:
        raise ValueError("Invalid installation record: " + folder.name)
    files = manifest.get("files", {})
    if "SKILL.md" not in files:
        raise ValueError("Incomplete installation record: " + folder.name)
    for name, sha in files.items():
        rel = Path(name)
        path = folder / rel
        if rel.is_absolute() or ".." in rel.parts or path.is_symlink():
            raise ValueError("Unsafe installed path: " + folder.name)
        if (
            folder.resolve() not in path.resolve().parents
            or not path.is_file()
            or digest(path) != sha
        ):
            raise ValueError("Locally changed or missing file: " + folder.name + "/" + name)
    extra = [
        p
        for p in folder.rglob("*")
        if (p.is_file() or p.is_symlink())
        and p.name != MARKER
        and "__pycache__" not in p.relative_to(folder).parts
        and p.relative_to(folder).as_posix() not in files
    ]
    if extra:
        raise ValueError("Untracked local files in skill: " + folder.name)
    return manifest


@contextmanager
def locked(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    lock = dest / ".scitaste-install.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError("Another install or stale lock exists: " + str(lock)) from None
    try:
        yield
    finally:
        lock.rmdir()


def install(dest: Path, names: list[str], rows: dict, update=False, root: Path = ROOT) -> dict:
    outcomes = {}
    with locked(dest):
        # Check the whole request before replacing any installed skill.
        for sid in names:
            folder = dest / sid
            if folder.exists() or folder.is_symlink():
                installed_manifest(folder)
                if not update:
                    raise ValueError(
                        "Skill already installed; use --update after verification: " + sid
                    )
        for sid in names:
            row = rows[sid]
            with tempfile.TemporaryDirectory(prefix=".scitaste-stage-", dir=dest) as temporary:
                stage = Path(temporary) / sid
                stage.mkdir()
                for name in row["files"]:
                    target = stage / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(root / "skills" / sid / name, target)
                manifest = {
                    "schema_version": 1,
                    "skill_id": sid,
                    "version": row["version"],
                    "repository": "https://github.com/Dustzx/SciTaste",
                    "files": {name: digest(stage / name) for name in row["files"]},
                }
                (stage / MARKER).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                folder = dest / sid
                backup = Path(temporary) / "previous"
                if folder.exists():
                    installed_manifest(folder)
                    folder.rename(backup)
                try:
                    # rename refuses a nonempty competing directory; no blanket overwrite.
                    stage.rename(folder)
                except OSError:
                    if backup.exists() and not folder.exists():
                        backup.rename(folder)
                    raise
                outcomes[sid] = row["version"]
    return {
        "status": "installed",
        "destination": str(dest),
        "skills": outcomes,
        "next": "Open the target project in your assistant and select a skill. "
        "Restart the client if its skill list has not refreshed.",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List skills and optional task presets")
    for command in ["install", "verify"]:
        sub = commands.add_parser(command)
        sub.add_argument("--tool", choices=[*HOST_DIRS, "generic"], default="codex")
        scope = sub.add_mutually_exclusive_group(required=True)
        scope.add_argument("--project", type=Path, help="Existing target project, not this library")
        scope.add_argument(
            "--user", action="store_true", help="Install for the current user's projects"
        )
        scope.add_argument(
            "--dest", type=Path, help="Explicit skills directory for any compatible host"
        )
        choose = sub.add_mutually_exclusive_group(required=True)
        choose.add_argument("--skill", nargs="+", help="One or more registered IDs")
        choose.add_argument("--preset", choices=PRESETS)
        choose.add_argument("--all", action="store_true", help="All fourteen skills")
        if command == "install":
            sub.add_argument(
                "--update", action="store_true", help="Update unmodified managed copies"
            )
    args = parser.parse_args(argv)
    try:
        rows = catalogue()
        if args.command == "list":
            result = {
                "skills": [
                    {k: row[k] for k in ["id", "version", "description"]} for row in rows.values()
                ],
                "presets": PRESETS,
            }
        else:
            dest, names = destination(args), selected(args, rows)
            if args.command == "install":
                result = install(dest, names, rows, args.update)
            else:
                result = {
                    "status": "verified",
                    "skills": {sid: installed_manifest(dest / sid)["version"] for sid in names},
                }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print("Skill setup failed: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
