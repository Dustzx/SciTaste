"""Bundle notices for dependencies actually linked into the Windows application."""

from pathlib import Path
import subprocess
import sys


def go(*args):
    return subprocess.check_output(["go", *args], text=True).strip()


items = {"Go runtime": Path(go("env", "GOROOT"))}
for row in go(
    "list",
    "-deps",
    "-tags",
    "desktop production",
    "-f",
    "{{if .Module}}{{.Module.Path}} {{.Module.Version}}|{{.Module.Dir}}{{end}}",
    ".",
).splitlines():
    if not row.strip() or row.startswith("scitaste/desktop "):
        continue
    module, location = row.split("|", 1)
    items[module] = Path(location)
with Path(sys.argv[1]).open("w", encoding="utf-8-sig", newline="\r\n") as f:
    print("SciTaste Desktop 0.2.0 / Third-party notices", file=f)
    for name, folder in sorted(items.items()):
        files = [
            p
            for p in folder.iterdir()
            if p.is_file() and p.stem.upper() in ("LICENSE", "NOTICE", "COPYING")
        ]
        if not files:
            raise RuntimeError("missing license " + name)
        print("\n" + name + "\n" + "=" * 60, file=f)
        for p in sorted(files):
            print(p.read_text(), file=f)
