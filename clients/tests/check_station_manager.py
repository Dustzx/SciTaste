"""Exercise local device administration using disposable browser fixtures."""

import os
import tempfile
from pathlib import Path
import time
from unittest.mock import patch
from station_manager import GLib, Manager
from gi.repository import Gdk
from station_access import Access, ScopeError


def pump(seconds=0.18):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        GLib.MainContext.default().iteration(False)
        time.sleep(0.005)


def screenshot(name):
    pump()
    w = panel.get_window()
    assert w.get_width() <= 850
    directory = os.getenv("SCITASTE_TEST_IMAGES")
    if directory:
        _, x, y = w.get_origin()
        Gdk.pixbuf_get_from_window(
            Gdk.get_default_root_window(), x, y, w.get_width(), w.get_height()
        ).savev(str(Path(directory) / (name + ".png")), "png", [], [])


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / ".local" / "workbench"
    access = Access(root)
    panel = Manager(access)
    panel.confirm = lambda *args: True
    panel.stack.set_visible_child_name("connect")
    panel.generate.clicked()
    local = access.redeem(panel.value.get_text())
    assert access.authorize(local, "send")["kind"] == "local"
    panel.tick()
    assert not panel.value.get_text()
    with patch("station_manager.windows_login_hint", return_value="user@workstation") as hint:
        panel.kind.set_active_id("windows")
        assert panel.enable.get_visible() and not panel.allow.get_active()
        assert "user@workstation" in panel.details.get_text()
        panel.generate.clicked()
        assert not panel.value.get_text()
        panel.enable.clicked()
        assert not panel.enable.get_visible()
        panel.generate.clicked()
        ticket = access.redeem(panel.value.get_text())
        info = access.authorize(ticket, "history")
        assert (info["kind"], info["scope"]) == ("private", "read")
        panel.switch("local")
        assert not panel.value.get_text()
    panel.kind.set_active_id("private")
    panel.generate.clicked()
    assert not panel.value.get_text()
    panel.enable.clicked()
    assert access.mode() == "private" and not panel.allow.get_active()
    screenshot("private")
    panel.generate.clicked()
    key = access.redeem(panel.value.get_text())
    assert access.authorize(key, "history")["scope"] == "read"
    try:
        access.authorize(key, "send")
    except ScopeError:
        pass
    else:
        raise AssertionError()
    panel.stack.set_visible_child_name("devices")
    screenshot("devices")
    assert len(panel.rows.get_children()) == 2
    panel.revoke(access.authorize(key, "access")["id"])
    assert len(panel.rows.get_children()) == 1
    panel.stack.set_visible_child_name("install")
    pump(0.7)
    screenshot("install")
    panel.toggle.clicked()
    assert access.mode() == "local"
    assert access.authorize(local, "access")
    pump(0.6)
    with patch("station_manager.deploy", return_value="fixture") as mock:
        panel.run.clicked()
        pump(0.6)
        mock.assert_called_once()
        assert not panel.busy
    panel.destroy()
    pump()
print("PASS device list, private read-only, pairing, single revoke, installation controls")
