"""Test installed station reuse without contacting a real workbench or user service."""

from contextlib import ExitStack
from pathlib import Path
import os
import sys
import tempfile
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root), str(root / "clients"), str(root / "workspace/scripts")]
import start
import station_link
import station_cli
import workbench_server

with tempfile.TemporaryDirectory() as folder:
    home = Path(folder)
    link = home / ".local/bin/scitaste-workbench"
    link.parent.mkdir(parents=True)
    link.symlink_to(root / "clients/workbench_server.py")
    with ExitStack() as stack:
        stack.enter_context(patch("sys.argv", ["start.py", "--station"]))
        stack.enter_context(patch.object(Path, "home", return_value=home))
        stack.enter_context(patch.object(workbench_server, "HOME", home / "state/workbench"))
        stack.enter_context(
            patch.object(workbench_server, "server", side_effect=AssertionError("double bind"))
        )
        stack.enter_context(patch.object(start.shutil, "which", return_value="/usr/bin/systemctl"))
        ctl = stack.enter_context(patch.object(start.subprocess, "run"))
        stack.enter_context(
            patch.object(station_cli, "doctor", return_value={"webReachable": True})
        )
        register = stack.enter_context(patch.object(station_link, "run"))
        stack.enter_context(patch("builtins.input", side_effect=["n", "y"]))
        ctl.return_value.returncode = 0
        old = os.umask(0o077)
        try:
            start.main()
            register.assert_not_called()
            start.main()
            register.assert_called_once()
            origin, access = register.call_args.args
            assert origin == "http://127.0.0.1:18769" and access.mode() == "private"
        finally:
            os.umask(old)
print("PASS installed workbench, decline, approve, no duplicate listener")
