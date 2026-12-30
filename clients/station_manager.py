"""Local GTK owner controls. No administrator operations are exposed over HTTP."""

from pathlib import Path
import os
import pwd
import socket
import ipaddress
import sqlite3
import subprocess
import threading
import time
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gio
from station_cli import doctor

ROOT = Path(__file__).resolve().parent
ADDRESS = "http://127.0.0.1:18768/"
CSS = b"""
#station {background:#f6f5fb;color:#2c223b}
#station label {color:#352748;font-family:"Noto Sans CJK SC";font-size:14px}
#station label.heading {font-weight:bold;font-size:21px}
#station label.muted {color:#695f79;font-size:13px}
#station label.warning {color:#9a3f1a}
#station .card {background:white;border:1px solid #e4dfef;border-radius:14px;padding:17px}
#station button {background:#fff;border:1px solid #ded7eb;border-radius:9px;box-shadow:none;padding:6px 13px}
#station button:hover {background:#efe9fc}
#station button.primary {background:#6840bd;border-color:#6840bd}
#station button.primary label {color:white;font-weight:bold}
#station button:disabled {opacity:0.5}
#station entry {font-size:16px;padding:5px;border-radius:9px}
#station .switcher button:checked {background:#e4dbf8}
"""


def box(row=False, spacing=10, card=False):
    widget = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL if row else Gtk.Orientation.VERTICAL, spacing=spacing
    )
    if card:
        widget.get_style_context().add_class("card")
    return widget


def label(text, style=""):
    item = Gtk.Label(label=text, xalign=0)
    item.set_line_wrap(True)
    item.set_max_width_chars(56)
    if style:
        item.get_style_context().add_class(style)
    return item


def button(text, callback, primary=False):
    item = Gtk.Button(label=text)
    item.connect("clicked", lambda *_: callback())
    if primary:
        item.get_style_context().add_class("primary")
    return item


def clear(widget):
    for child in widget.get_children():
        widget.remove(child)


def windows_login_hint():
    """Displayed only by the local owner wizard. Never bundled with the client."""
    user = pwd.getpwuid(os.getuid()).pw_name
    addresses = []
    try:
        rows = subprocess.check_output(
            ["ip", "-o", "-4", "addr", "show", "up", "scope", "global"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=1,
        )
        for row in rows.splitlines():
            fields = row.split()
            if len(fields) < 4 or fields[1].startswith(("docker", "veth", "br-", "virbr")):
                continue
            ip = ipaddress.ip_interface(fields[3]).ip
            if ip.is_private and not ip.is_loopback:
                addresses.append(str(ip))
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    addrs = " 或 ".join(user + "@" + host for host in (addresses[:3] or [socket.gethostname()]))
    try:
        key = subprocess.check_output(
            ["ssh-keygen", "-E", "sha256", "-lf", "/etc/ssh/ssh_host_ed25519_key.pub"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=1,
        )
        fingerprint = "ED25519 主机指纹  " + key.split()[1]
    except (OSError, IndexError, subprocess.SubprocessError):
        fingerprint = "请向管理员确认 SSH 主机指纹。"
    return (
        "在 Windows 选择「首次连接」，填写可达地址或已有 SSH 别名。\n"
        + "参考地址  "
        + addrs
        + "\n"
        + fingerprint
        + "\n"
        + "请核对同类型指纹，登录成功后再生成配对码。"
    )


def deploy():
    run = subprocess.run(
        ["/bin/bash", str(ROOT / "workbench/install.sh")],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
    )
    if run.returncode:
        raise RuntimeError("部署未完成。请在工程目录执行 bash workbench/install.sh 查看检查结果。")
    return "工作台服务已就绪。正在核对工具和账号。"


class Manager(Gtk.Window):
    def __init__(self, access, parent=None, connect=False):
        super().__init__(title="SciTaste · 设备与连接", transient_for=parent)
        self.access = access
        self.set_name("station")
        self.set_icon_from_file(str(ROOT / "workbench" / "brand.png"))
        self.set_default_size(760, 710)
        self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        self.style = Gtk.CssProvider()
        self.style.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), self.style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.dead = self.busy = False
        self.current = None

        shell = box(spacing=14)
        shell.set_border_width(22)
        self.add(shell)
        header = box(True)
        header.pack_start(label("设备与连接", "heading"), True, True, 0)
        self.mode = label("", "muted")
        header.add(self.mode)
        shell.add(header)
        self.stack = Gtk.Stack()
        tabs = Gtk.StackSwitcher(stack=self.stack)
        tabs.get_style_context().add_class("switcher")
        shell.add(tabs)
        shell.pack_start(self.stack, True, True, 0)
        self.devices = box()
        self.wizard = box()
        self.station = box()
        from station_tools_ui import Panel

        self.note = label("", "muted")
        self.tools = Panel(self)
        for name, title, content in [
            ("devices", "授权管理", self.devices),
            ("connect", "连接设备", self.wizard),
            ("tools", "AI 工具", self.tools.view),
            ("install", "部署与检查", self.station),
        ]:
            scroll = Gtk.ScrolledWindow()
            scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            scroll.add(content)
            self.stack.add_titled(scroll, name, title)
        shell.add(self.note)
        self.build_devices()
        self.build_wizard()
        self.build_deploy()
        self.show_all()
        self.stack.set_visible_child_name("connect" if connect else "devices")
        self.stack.connect("notify::visible-child-name", self.change_tab)
        self.refresh()
        self.instructions()
        self.timer = GLib.timeout_add_seconds(1, self.tick)
        self.connect("destroy", self.closed)

    def closed(self, *_):
        self.dead = True
        GLib.source_remove(self.timer)
        Gtk.StyleContext.remove_provider_for_screen(self.get_screen(), self.style)

    def change_tab(self, *_):
        self.note.set_text("")
        self.hide_code()
        self.refresh()
        self.tools.key.set_text("")
        if self.stack.get_visible_child_name() == "tools":
            self.tools.feedback.set_text("")
            self.tools.load()
        if self.stack.get_visible_child_name() == "install":
            self.check()

    def confirm(self, title, detail):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, text=title)
        dialog.format_secondary_text(detail)
        dialog.add_buttons("取消", Gtk.ResponseType.CANCEL, "确认", Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.CANCEL)
        ok = dialog.run() == Gtk.ResponseType.OK
        dialog.destroy()
        return ok

    def build_devices(self):
        card = box(card=True)
        top = box(True)
        self.count = label("")
        top.pack_start(self.count, True, True, 0)
        top.add(button("刷新", self.refresh))
        top.add(button("＋ 连接设备", lambda: self.stack.set_visible_child_name("connect"), True))
        card.add(top)
        self.rows = box()
        card.add(self.rows)
        card.add(label("每条记录对应一次浏览器授权。请和浏览器侧栏的编号末六位核对。", "muted"))
        self.devices.add(card)
        card = box(card=True)
        card.add(label("手机工作台"))
        card.add(
            label(
                "SciTaste Open 使用独立的二维码配对。在可信网络中运行 SciTaste-Station.pyz，使用 Android 应用扫码。",
                "muted",
            )
        )
        self.devices.add(card)

    def refresh(self):
        mode = self.access.mode()
        self.mode.set_text(
            ("本地模式" if mode == "local" else "私有工作站") + "   ·   云协同未启用"
        )
        self.toggle.set_label("启用私有配对" if mode == "local" else "退回本地模式")
        rows = self.access.grants()
        self.count.set_text("浏览器授权   " + str(len(rows)))
        clear(self.rows)
        if not rows:
            self.rows.add(label("当前没有有效的浏览器授权。", "muted"))
        for item in rows:
            row = box(True)
            slot = item["id"]
            title = (
                ("私有工作站" if item["kind"] == "private" else "本机")
                + "  ·  "
                + ("可对话" if item["scope"] == "chat" else "只读")
            )
            desc = label(title + "   /   " + slot[-6:])
            desc.set_tooltip_text(slot)
            row.pack_start(desc, True, True, 0)
            row.add(
                label(
                    time.strftime("%m-%d %H:%M", time.localtime(item["expires"])) + " 到期", "muted"
                )
            )
            row.add(button("撤销", lambda ident=slot: self.revoke(ident)))
            self.rows.add(row)
        self.rows.show_all()
        self.enable.set_visible(
            self.kind.get_active_id() in ("private", "windows") and mode == "local"
        )

    def revoke(self, slot):
        if self.confirm(
            "撤销浏览器授权 " + slot[-6:] + "？", "后续访问会被拒绝，已启动的任务将继续运行。"
        ):
            removed = self.access.revoke(slot)
            self.refresh()
            self.note.set_text("已撤销授权" if removed else "该授权已失效")

    def switch(self, target):
        text = (
            "允许签发私有码，默认只读。Windows 桌面版可通过已有 SSH 登录自动建立隧道。"
            if target == "private"
            else "全部私有浏览器配对和未兑换的私有码将失效，本机配对保留。"
        )
        if self.confirm("启用私有配对？" if target == "private" else "退回本地模式？", text):
            self.access.configure(target)
            self.refresh()
            self.instructions()
            self.check()

    def build_wizard(self):
        card = box(card=True)
        self.wizard.add(card)
        card.add(label("1   选择连接方式"))
        self.kind = Gtk.ComboBoxText()
        for key, title in [
            ("local", "本机浏览器"),
            ("windows", "Windows 桌面版 · 首次连接"),
            ("private", "另一台电脑 · SSH 隧道"),
        ]:
            self.kind.append(key, title)
        self.kind.set_active_id("local")
        card.add(self.kind)
        self.details = label("", "muted")
        self.details.set_selectable(True)
        card.add(self.details)
        self.enable = button("启用私有配对", lambda: self.switch("private"))
        card.add(self.enable)
        self.allow = Gtk.CheckButton(label="允许发送消息及停止本次配对发起的回复")
        card.add(self.allow)
        self.warning = label("", "warning")
        card.add(self.warning)
        self.generate = button("2   生成一次性配对码", self.issue, True)
        card.add(self.generate)
        self.result = box(card=True)
        self.wizard.add(self.result)
        self.result.add(label("3   在目标设备输入配对码"))
        self.value = Gtk.Entry(editable=False)
        self.result.add(self.value)
        self.remaining = label("", "muted")
        self.result.add(self.remaining)
        self.launch = button(
            "打开本机工作台", lambda: Gio.AppInfo.launch_default_for_uri(ADDRESS, None)
        )
        self.result.add(self.launch)
        self.kind.connect("changed", self.instructions)
        self.allow.connect("toggled", self.hide_code)

    def hide_code(self, *_):
        self.current = None
        self.result.hide()
        self.value.set_text("")

    def instructions(self, *_):
        self.hide_code()
        kind = self.kind.get_active_id()
        self.allow.set_active(kind == "local")
        self.launch.set_visible(kind == "local")
        self.enable.set_visible(kind in ("private", "windows") and self.access.mode() == "local")
        self.details.set_text(
            windows_login_hint()
            if kind == "windows"
            else {
                "local": "在这台电脑打开 " + ADDRESS + "，输入下方配对码。",
                "private": "在另一台电脑的终端运行以下命令，将 my-station 换成自己的 SSH 主机别名。\nssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18768:127.0.0.1:18768 my-station\n保持隧道打开，在那台电脑访问 "
                + ADDRESS,
            }[kind]
        )
        self.warning.set_text("只读也能查看最近 200 个会话的内容。仅向本人可信设备提供配对码。")

    def issue(self):
        kind = self.kind.get_active_id()
        try:
            code = self.access.issue(
                "private" if kind == "windows" else kind,
                "chat" if self.allow.get_active() else "read",
            )
            lifetime = 120
        except (ValueError, OSError, subprocess.SubprocessError, sqlite3.Error) as exc:
            self.note.set_text(
                str(exc) if isinstance(exc, ValueError) else "签发失败，请检查本机服务。"
            )
            return
        self.current = (kind, time.monotonic() + lifetime)
        self.note.set_text("")
        self.value.set_text(code)
        self.result.show()
        self.tick()

    def tick(self):
        if self.current:
            kind, deadline = self.current
            left = int(deadline - time.monotonic())
            if left <= 0:
                self.hide_code()
                self.note.set_text("配对码已过期，请重新生成。")
            elif not self.access.pending(self.value.get_text()):
                self.hide_code()
                self.refresh()
                self.note.set_text("配对码已使用或被替换，请在授权管理中核对。")
            else:
                self.remaining.set_text(str(left) + " 秒内有效。请勿转发或截图。")
        elif self.stack.get_visible_child_name() == "devices" and int(time.monotonic()) % 5 == 0:
            self.refresh()
        return True

    def build_deploy(self):
        card = box(card=True)
        self.station.add(card)
        card.add(label("本机工作台服务"))
        self.checks = label("检查中…", "muted")
        card.add(self.checks)
        actions = box(True)
        self.run = button("安装或启动工作台", lambda: self.check(True), True)
        actions.add(self.run)
        actions.add(button("重新检查", self.check))
        card.add(actions)
        card.add(
            label(
                "仅配置当前用户的网页工作台和设备管理入口。服务监听回环地址，不更改手机、GPU 或公网设置。",
                "muted",
            )
        )
        settings = box(card=True)
        settings.add(label("私有工作站"))
        self.toggle = button(
            "", lambda: self.switch("private" if self.access.mode() == "local" else "local")
        )
        settings.add(self.toggle)
        settings.add(label("私有配对需要可信隧道。切回本地模式会撤销所有私有浏览器授权。", "muted"))
        self.station.add(settings)

    def check(self, install=False):
        if self.busy:
            return
        self.busy = True
        self.run.set_sensitive(False)
        self.checks.set_text("正在部署…" if install else "正在检查…")

        def work():
            try:
                result = deploy() if install else ""
                status = doctor(self.access)
                report = "\n".join(
                    name + "　" + ("✓" if status[key] else missing)
                    for key, name, missing in [
                        ("webReachable", "网页服务", "未连接，请安装或启动"),
                        ("codexInstalled", "Codex 工具", "未发现，请先安装"),
                        ("aiAccountSelected", "默认账号", "请在桌面版资源管理中选择"),
                    ]
                )
            except Exception as exc:
                result = ""
                report = (
                    str(exc)
                    if isinstance(exc, RuntimeError)
                    else "检查失败，请核对用户服务和本地目录。"
                )
            GLib.idle_add(self.checked, result, report)

        threading.Thread(target=work, daemon=True).start()

    def checked(self, result, report):
        if not self.dead:
            self.busy = False
            self.run.set_sensitive(True)
            self.note.set_text(result)
            self.checks.set_text(report)
            self.refresh()
        return False


def main(access, tools=False):
    if not Gtk.init_check()[0]:
        raise SystemExit("请在图形桌面打开，终端可运行 scitaste-workbench devices")
    window = Manager(access)
    if tools:
        window.stack.set_visible_child_name("tools")
    window.connect("destroy", lambda *_: Gtk.main_quit())
    window.present()
    Gtk.main()
