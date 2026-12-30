"""Exercise the installer in a clean simulated user home. Never control real units."""

from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    project = home / "fixture"
    fake = home / "fake"
    fake.mkdir()
    (project / "workbench").mkdir(parents=True)
    shutil.copyfile(root / "workbench/install.sh", project / "workbench/install.sh")
    (project / "mobile").mkdir()
    for item in (
        "station_tools.py",
        "station_tools_ui.py",
        "qwen_workbench.py",
        "shared_chat.py",
        "mobile/qwen.py",
        "mobile/agents.py",
        "station_cli.py",
        "station_access.py",
        "station_presence.py",
        "station_manager.py",
        "workbench/index.html",
        "workbench/app.js",
        "workbench/style.css",
    ):
        (project / item).touch()
    app = project / "workbench_server.py"
    app.write_text("""#!/usr/bin/python3
if __name__=='__main__':
    import json
    print(json.dumps({'webReachable':True}))
""")
    app.chmod(0o700)
    ctl = fake / "systemctl"
    ctl.write_text('#!/bin/sh\necho "$@" >> "$HOME/calls"\nexit 0\n')
    ctl.chmod(0o700)
    env = dict(HOME=tmp, PATH=str(fake) + ":/usr/bin:/bin", LANG="C.UTF-8")

    def install():
        return subprocess.run(
            ["/bin/bash", project / "workbench/install.sh"],
            cwd=home,
            env=env,
            text=True,
            capture_output=True,
            timeout=15,
        )

    first = install()
    assert first.returncode == 0, first.stderr
    link = home / ".local/bin/scitaste-workbench"
    assert link.resolve() == app
    config = home / ".config/systemd/user/scitaste-workbench.service"
    assert "ExecStart=%h/.local/bin/scitaste-workbench serve" in config.read_text()
    assert config.stat().st_mode & 0o777 == 0o600
    assert install().returncode == 0
    calls = (home / "calls").read_text()
    assert "enable --now" in calls and "restart" not in calls
    config.write_text("user settings")
    assert install().returncode != 0 and config.read_text() == "user settings"
    assert (home / "calls").read_text().count("enable --now") == 2
    print("PASS isolated install, repeat deployment, no forced restart, custom unit protected")
