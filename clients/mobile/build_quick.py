"""Build the desktop entry without requiring Python or OpenSSL on the user's computer."""

from pathlib import Path
import subprocess
import sys
import os

root = Path(__file__).resolve().parent
os.chdir(root)
platform_args = ["--windowed"] if sys.platform in ("win32", "darwin") else []
subprocess.run(
    [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir" if sys.platform == "darwin" else "--onefile",
        "--name",
        "SciTaste",
        "--paths",
        str(root.parents[1] / "workspace/scripts"),
        "--add-data",
        "web:web",
        "--collect-data",
        "certifi",
        *platform_args,
        "quick.py",
    ],
    check=True,
)
exe = root / "dist" / ("SciTaste.exe" if sys.platform == "win32" else "SciTaste")
if sys.platform == "darwin":
    exe = root / "dist/SciTaste.app/Contents/MacOS/SciTaste"
subprocess.run([str(exe), "--smoke"], check=True, timeout=60)
