"""Build a self-contained Python workstation launcher from an explicit allowlist."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import segno
from importlib.metadata import distribution

root = Path(__file__).resolve().parent
output = root / ".local" / "SciTaste-Station.pyz"
output.parent.mkdir(exist_ok=True)
qr = Path(segno.__file__).parent
dist = distribution("segno")
assert dist.version == "1.6.6"
with output.open("wb") as f:
    f.write(b"#!/usr/bin/env python3\n")
    with ZipFile(f, "w", compression=ZIP_DEFLATED) as z:
        for name in ["desk.py", "agents.py", "qwen.py", "server.py", "pairing.py", "features.py"]:
            z.write(root / name, name)
        z.write(root.parents[1] / "workspace/scripts/station_link.py", "station_link.py")
        for name in ("index.html", "app.js", "style.css", "icon.png", "app.webmanifest"):
            z.write(root / "web" / name, "web/" + name)
        for p in qr.glob("*.py"):
            z.write(p, "segno/" + p.name)
        licence = next(x for x in dist.files if x.name == "LICENSE")
        z.write(dist.locate_file(licence), "segno/LICENSE")
        z.writestr(
            "__main__.py",
            """import runpy,sys
sys.argv.insert(1,'--pair')
runpy.run_module('server',run_name='__main__')
""",
        )
output.chmod(0o755)
print(output.name)
