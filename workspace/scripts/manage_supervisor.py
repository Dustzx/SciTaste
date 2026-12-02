"""Install/control the local persistent project supervisor. No job contracts added."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICE = "scitaste-supervisor.service"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["install", "start", "stop", "restart", "status"]
    )
    args = parser.parse_args()
    if args.action == "install":
        unit = (
            (ROOT / "deploy" / SERVICE)
            .read_text()
            .replace("@ROOT@", str(ROOT))
            .replace(
                "@PYTHON@",
                str(ROOT / ".venv/bin/python")
                if (ROOT / ".venv/bin/python").is_file()
                else sys.executable,
            )
        )
        directory = (
            Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
            / "systemd/user"
        )
        directory.mkdir(parents=True, exist_ok=True)
        (directory / SERVICE).write_text(unit)
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "--user", "enable", "--now", SERVICE], check=True)
    else:
        subprocess.run(
            ["systemctl", "--user", args.action, SERVICE, "--no-pager"], check=True
        )


if __name__ == "__main__":
    main()
