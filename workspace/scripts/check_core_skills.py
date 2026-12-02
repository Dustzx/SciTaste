"""Check compact handoffs, complete portable ZIPs and source-bound revisions."""
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch
import platform_skills as skills


def main():
    checks = []

    def check(ok, label):
        assert ok, label
        checks.append(label)

    catalog = skills.catalog()
    for row in catalog["skills"]:
        sid = row["id"]
        skill = skills.get(sid)
        prepared = skills.task(sid, "./my-project", "Explain the available evidence")
        check(prepared["status"] == "awaiting_assistant" and prepared["model_calls"] == 0,
              sid + " preparation does not execute")
        check([x["id"] for x in skill["bundle_skills"]] == [sid],
              sid + " does not eagerly bundle unrelated workflows")
        entry = next(x for x in skill["documents"] if x["path"] == skill["entry"])
        check(entry["content"] in prepared["prompt"], sid + " entry reaches handoff")
        refs = [x for x in skill["documents"] if x["path"] != skill["entry"]]
        check(all(x["sha256"] in prepared["prompt"] and x["content"] not in prepared["prompt"] for x in refs),
              sid + " supporting files indexed rather than pasted")
        with zipfile.ZipFile(io.BytesIO(skills.package(sid, prepared))) as archive:
            manifest = json.loads(archive.read("MANIFEST.json"))
            check(manifest["revision"] == prepared["skill_revision"] and archive.read("TASK.md").decode() == prepared["prompt"],
                  sid + " exact prepared task and full revision retained")
            check(all(hashlib.sha256(archive.read(f["path"])).hexdigest() == f["sha256"] and len(archive.read(f["path"])) == f["bytes"] for f in manifest["files"]),
                  sid + " all ZIP member hashes and lengths match")
            check(all(archive.read(d["path"]).decode() == d["content"] for d in skill["documents"]),
                  sid + " complete supporting content remains portable")
            check(not any(Path(n).is_absolute() or ".." in Path(n).parts for n in archive.namelist()),
                  sid + " safe ZIP paths")
    for request in [{"skill": ["unknown"]}, {"skill": ["../secret"]},
                    {"skill": ["research-report"], "revision": ["0" * 64]},
                    {"skill": ["research-report"], "format": ["task"], "goal": ["x" * 2001]}]:
        try:
            skills.response(request)
        except (KeyError, ValueError):
            checks.append("invalid request rejected")
        else:
            raise AssertionError(request)
    with tempfile.TemporaryDirectory(prefix="scitaste-skill-portable-") as temp:
        root = Path(temp)
        shutil.copytree(skills.SKILLS, root / "skills")
        script = root / "workspace/scripts/platform_skills.py"
        script.parent.mkdir(parents=True)
        shutil.copyfile(Path(skills.__file__), script)
        output = subprocess.check_output([sys.executable, str(script), "task", "research-report", "--project", "./elsewhere"], cwd=root, text=True)
        check("./elsewhere" in output and "research-report/SKILL.md" in output,
              "relocated repository prepares compact handoff")
        with patch.object(skills, "SKILLS", root / "skills"):
            prepared = skills.task("research-report")
            ref = root / "skills/research-report/references/report-template.md"
            ref.write_text(ref.read_text() + "\nAdditional reader question.\n")
            updated = skills.task("research-report")
            check(updated["skill_revision"] != prepared["skill_revision"], "reference edit invalidates prepared revision")
            with zipfile.ZipFile(io.BytesIO(skills.package("research-report", updated))) as archive:
                check("Additional reader question." in archive.read("research-report/references/report-template.md").decode(),
                      "updated reference reaches portable ZIP")
            try:
                skills.package("research-report", prepared)
            except ValueError:
                checks.append("stale task package rejected")
            else:
                raise AssertionError("stale prepared revision")
            other = root / "skills/research-paper-iteration/SKILL.md"
            prior = skills.get("research-report")["revision"]
            other.write_text(other.read_text() + "\nUnrelated procedure revision.\n")
            check(skills.get("research-report")["revision"] == prior,
                  "unrelated procedure does not invalidate selected package")
            path = root / "skills/catalog.json"
            value = json.loads(path.read_text());value["skills"][0]["files"].append("../catalog.json")
            path.write_text(json.dumps(value))
            try:
                skills.get("research-report")
            except ValueError:
                checks.append("file traversal rejected")
            else:
                raise AssertionError("traversal")
        with patch.object(skills, "MAX_PACKAGE", 1):
            try:
                skills.package("research-report")
            except ValueError:
                checks.append("package byte bound enforced")
            else:
                raise AssertionError("byte bound")
    print(json.dumps({"passed_checks": len(checks), "checks": checks, "model_calls": 0}))


if __name__ == "__main__":
    main()
