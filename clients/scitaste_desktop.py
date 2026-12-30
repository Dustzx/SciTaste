#!/usr/bin/python3 -B
"""Local SciTaste workspace. The research webview never receives account actions."""

import os
import sys
import time
import subprocess
import threading
from desktop_conversation import Conversation
import desktop_chat as dc
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime
from html import escape
from urllib.parse import urlsplit
import gi

gi.require_version("Gtk", "3.0")
try:
    gi.require_version("WebKit2", "4.1")
except ValueError:
    gi.require_version("WebKit2", "4.0")
from gi.repository import Gtk, Gdk, GLib, Gio, WebKit2 as Web
import linux_accounts as accounts
import desktop_accounts as api

HERE = Path(__file__).resolve().parent
ICON = HERE / "workbench" / "brand.png"
WEB = "http://127.0.0.1:8765/"
CSS = (HERE / "desktop_codex.css").read_text()
LAUNCH = HERE / "linux_accounts.py"


def link(action, text, name="", style=""):
    return f'<a class="{style}" href="scitaste:{action}/{escape(name)}">{text}</a>'


def window_html(window):
    minutes, value, reset = window
    key = {300: "5 小时", 10080: "每周", None: "当前窗口"}.get(minutes, f"{minutes} 分钟")
    note = "重置时间未知"
    if reset:
        note = (
            datetime.fromtimestamp(reset).strftime("%m 月 %d 日 %H:%M 重置")
            if reset > time.time()
            else "已到重置时间，请刷新"
        )
    color = "background:#d77d32;" if value <= 15 else ""
    return f'<div><div class="meter">{key}剩余<b>{value:g}%</b></div><div class="track"><div style="{color}width:{value}%"></div></div><small>{note}</small></div>'


# The workbench exposes only registered commands. Web links do not get an
# account bridge. Additional tools can use their own view and auth handler.
TOOLS = {
    "codex": ("账号管理", None),
    "resources": ("GPU 与资源", "resources"),
}


def dashboard(rows, ok, show_email, stamp, busy, working="", selected=""):
    html = [
        """<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy"
      content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
      <style>""",
        CSS,
        '</style><main><div class="kicker">SCITASTE　/　RESOURCES</div><header><h1>资源管理</h1>'
        + link("chat", "← 返回聊天")
        + "</header><nav>",
    ]
    for tool, (title, route) in TOOLS.items():
        html.append(link("tool", title, tool, "selected" if tool == "codex" else ""))
    html.append(
        '</nav><header><div><h2>Codex 账号</h2><span class="muted">设为默认后，下一轮聊天生效。VS Code 请执行「重新加载窗口」同步账号。</span></div><div class="actions">'
    )
    if not working:
        html.append(
            link("refresh", "↻　刷新") if not busy else '<span class="muted">查询中…</span>'
        )
        html.append(link("add", "＋ 登录新账号", style="primary"))
    html.append('</div></header><div class="tools">')
    if stamp:
        html.append(
            '<span class="badge">●　代理已验证</span>'
            if ok
            else '<span class="badge warn">代理不可用</span>'
        )
    count = sum(r["state"] == "已登录" for r in rows)
    shared = {}
    duplicate_count = 0
    for group in api.groups(rows):
        if len(group) > 1:
            duplicate_count += len(group) - 1
            for row in group:
                shared[row["name"]] = group
    suffix = f"　·　{duplicate_count} 个重复登录" if duplicate_count else ""
    html.append(f'<span class="muted">{len(rows)} 个配置　·　{count} 个已登录{suffix}</span>')
    if working:
        html.append('<span class="badge">' + escape(working) + "</span>")
    html.append(
        '<span class="right">'
        + link("mask", "隐藏邮箱" if show_email else "显示邮箱", style="text")
        + "</span></div>"
    )
    emails = [r.get("email", "").casefold() for r in rows]
    for i, r in enumerate(rows):
        name = r["name"]
        color, bg = [("#7047b5", "#eee5ff"), ("#13836b", "#daf5eb"), ("#3868b0", "#dceaff")][i % 3]
        ready = r["state"] == "已登录"
        email = r.get("email", "")
        info = [r.get("plan", "").title()]
        if email:
            info.append(
                email
                if show_email
                else (email[:1] + "•••@" + email.rsplit("@", 1)[-1] if "@" in email else "•••")
            )
            if name in shared:
                info.append("同一账号")
            elif emails.count(email.casefold()) > 1:
                info.append("同一邮箱")
        desc = escape("　·　".join(filter(bool, info))) or (
            "原生登录" if name == "default" else "本地账号"
        )
        badge = "badge" if ready else "badge warn"
        html.append(f'''<article style="--ink:{color};--wash:{bg}"><div class="line"><div class="id">
           <div class="avatar">{escape(name[0].upper())}</div><div><strong>{escape("VS Code 原生" if name == accounts.DEFAULT else name)}</strong>
           <span class="{badge}">{escape(r["state"])}</span><br><small>{desc}</small></div></div><div class="actions">''')
        if name == accounts.DEFAULT:
            match = next((x["name"] for x in shared.get(name, []) if x["name"] != name), None)
            if match and not working:
                html.append(link("select", "设 " + match + " 为默认", match))
            else:
                html.append("<small>仅查看 · 请单独添加账号</small>")
        elif not working and ready:
            html.append(
                link("logout", "退出登录", name, "exit")
                + link("code", "VS Code", name)
                + link("select", "", name, "choice")
            )
        elif not working and r["state"] == "未登录":
            html.append(link("device", "设备码登录", name) + link("login", "登录", name, "primary"))
        html.append("</div></div>")
        group = shared.get(name, [r])
        if len(group) > 1:
            others = "、".join(
                "VS Code 原生" if item["name"] == accounts.DEFAULT else escape(item["name"])
                for item in group
                if item["name"] != name
            )
            html.append(f'<p class="badge warn">与 {others} 登录了同一账号，共用一份额度。</p>')
        if name != group[0]["name"]:
            html.append(
                "<small>额度与重置时间见 "
                + escape(
                    "VS Code 原生" if group[0]["name"] == accounts.DEFAULT else group[0]["name"]
                )
                + "。</small>"
            )
        elif api.representative(group)["windows"]:
            html.append('<div class="windows">')
            html.extend(window_html(w) for w in api.representative(group)["windows"])
            html.append("</div>")
        elif r["error"]:
            html.append('<p class="muted">' + escape(r["error"]) + "</p>")
        html.append("</article>")
    if not rows and stamp:
        html.append("<p>无法读取账号目录，请检查本机配置。</p>")
    html.append(
        f'<div class="bottom"><span>{stamp}</span><span>本地时间　·　页面可见时每 5 分钟更新</span></div></main>'
    )
    return "".join(html)


def button(text, callback, tip=None):
    b = Gtk.Button.new_with_label(text)
    b.connect("clicked", lambda *_: callback())
    if tip:
        b.set_tooltip_text(tip)
    return b


class Shell(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="SciTaste")
        work = (
            Gdk.Display.get_default().get_primary_monitor()
            or Gdk.Display.get_default().get_monitor(0)
        )
        bounds = work.get_workarea()
        self.set_default_size(min(1330, bounds.width - 40), min(850, bounds.height - 94))
        self.set_size_request(740, 480)
        self.set_icon_from_file(str(ICON))
        self.rows = []
        self.ok = self.busy = self.working = self.reveal = False
        self.refresh_after = False
        self.stamp = ""
        self.last = 0
        self.header = Gtk.HeaderBar(show_close_button=True)
        self.set_titlebar(self.header)
        group = Gtk.Box(spacing=4)
        self.tabs = {}
        for route, title in [("desktop", "主页"), ("workspace", "工作台"), ("my-taste", "我的")]:
            b = button(title, lambda r=route: self.navigate(r))
            group.add(b)
            self.tabs[route] = b
        self.header.set_custom_title(group)
        self.header.pack_start(button("‹", self.back, "返回  Alt+←"))
        self.header.pack_start(button("↻", self.reload, "刷新  F5"))
        menu = Gtk.MenuButton(label="常用入口")
        pop = Gtk.Popover.new(menu)
        choices = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, margin=8)
        for route, text in [
            ("desktop?all=1", "全部应用"),
            ("progress", "研究进展"),
            ("experiments", "实验工作台"),
            ("accounts", "资源管理 · 账号管理"),
            ("resources", "GPU 与资源"),
            ("community", "研究社区"),
            ("shortlist", "研究清单"),
            ("skills", "核心技能"),
        ]:
            choices.add(button(text, lambda r=route: (pop.popdown(), self.navigate(r))))
        choices.add(button("AI 工具", lambda: (pop.popdown(), self.manage_devices(tools=True))))
        choices.add(button("设备与连接", lambda: (pop.popdown(), self.manage_devices())))
        choices.add(button("配对网页版", lambda: (pop.popdown(), self.pair_browser())))
        choices.show_all()
        pop.add(choices)
        menu.set_popover(pop)
        self.header.pack_end(menu)
        self.header.pack_end(button("↗", self.open_web, "在浏览器打开当前工作台"))
        css = Gtk.CssProvider()
        css.load_from_data(b"""headerbar {background:#271d38;color:#fff;border:0;box-shadow:none;min-height:44px;}
          headerbar button {color:#eee6fa;text-shadow:none;background:transparent;box-shadow:none;border:0;border-radius:9px;padding:4px 13px;}
          headerbar button:hover {background:#413452;} headerbar button.selected {background:#62478a;color:white;font-weight:bold;}
          headerbar button.titlebutton {padding:3px;} headerbar button.titlebutton.close:hover {background:#b74955;}""")
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.stack = Gtk.Stack()
        self.add(self.stack)
        data = accounts.ROOT.parent / "desktop-web"
        accounts.private(data, True)
        manager = Web.WebsiteDataManager(
            base_data_directory=str(data / "data"), base_cache_directory=str(data / "cache")
        )
        self.web = Web.WebView.new_with_context(
            Web.WebContext.new_with_website_data_manager(manager)
        )
        self.web.connect("decide-policy", self.web_policy)
        self.web.connect("load-failed", self.failed)
        self.web.connect("notify::uri", lambda *_: self.highlight())
        self.stack.add_named(self.web, "web")
        self.local = Web.WebView.new_with_context(Web.WebContext.new_ephemeral())
        self.local.get_settings().set_enable_javascript(False)
        self.local.get_settings().set_hardware_acceleration_policy(
            Web.HardwareAccelerationPolicy.NEVER
        )
        self.local.connect("decide-policy", self.account_policy)
        self.stack.add_named(self.local, "accounts")
        self.branches = set()
        self.chat = Conversation(self, ICON)
        self.stack.add_named(self.chat, "chat")
        self.stack.add_named(
            button("无法连接本地工作台，点击重试", lambda: self.navigate("desktop")), "offline"
        )
        self.connect("key-press-event", self.key)
        self.connect("delete-event", self.closing)
        self.show_all()
        self.web.load_uri(WEB + "#/desktop")
        self.navigate("workspace")
        self.timer = GLib.timeout_add_seconds(15, self.tick)

    def closing(self, *_):
        if self.branches:
            self.notice("请先关闭对话分支窗口。")
            return True
        if self.chat.session and not self.chat.loading:
            self.notice("请先等待回复完成或点击停止。")
            return True
        if self.working:
            self.notice("请先完成或关闭登录窗口。")
            return True
        GLib.source_remove(self.timer)
        return False

    def key(self, w, event):
        if event.keyval == Gdk.KEY_F5:
            self.reload()
        elif event.state & Gdk.ModifierType.MOD1_MASK and event.keyval == Gdk.KEY_Left:
            self.back()
        elif event.state & Gdk.ModifierType.CONTROL_MASK and event.keyval in (
            Gdk.KEY_1,
            Gdk.KEY_2,
            Gdk.KEY_3,
        ):
            self.navigate(list(self.tabs)[event.keyval - Gdk.KEY_1])
        else:
            return False
        return True

    def in_accounts(self):
        return self.stack.get_visible_child_name() == "accounts"

    def highlight(self):
        route = (
            "workspace"
            if self.stack.get_visible_child_name() in ("accounts", "chat")
            else ("my-taste" if "#/my-taste" in (self.web.get_uri() or "") else "desktop")
        )
        for k, b in self.tabs.items():
            (b.get_style_context().add_class if k == route else b.get_style_context().remove_class)(
                "selected"
            )

    def navigate(self, route):
        if route == "workspace":
            self.stack.set_visible_child_name("chat")
            if not self.chat.session:
                self.chat.reload_list()
            self.chat.editor.grab_focus()
        elif route == "accounts":
            self.stack.set_visible_child_name("accounts")
            self.render()
            self.tick()
        else:
            self.stack.set_visible_child_name("web")
            self.web.load_uri(WEB + "#/" + route)
        self.highlight()

    def back(self):
        if self.in_accounts():
            self.navigate("workspace")
        elif self.stack.get_visible_child_name() == "chat":
            self.navigate("desktop")
        elif self.web.can_go_back():
            self.web.go_back()
        else:
            self.navigate("desktop")

    def reload(self):
        if self.in_accounts():
            self.refresh()
        elif self.stack.get_visible_child_name() == "chat":
            self.chat.read()
        elif self.stack.get_visible_child_name() == "offline":
            self.navigate("desktop")
        else:
            self.web.reload()

    def failed(self, view, event, uri, error):
        if self.stack.get_visible_child_name() == "web" and not error.matches(
            Web.network_error_quark(), Web.NetworkError.CANCELLED
        ):
            self.stack.set_visible_child_name("offline")
        return True

    def manage_devices(self, connect=False, tools=False):
        from station_manager import Manager
        from workbench_server import HOME, Access

        if not getattr(self, "devices", None):
            self.devices = Manager(Access(HOME), self, connect)
            self.devices.connect("destroy", lambda *_: setattr(self, "devices", None))
        elif connect:
            self.devices.kind.set_active_id("local")
            self.devices.stack.set_visible_child_name("connect")
        if tools:
            self.devices.stack.set_visible_child_name("tools")
        self.devices.present()

    def pair_browser(self):
        self.manage_devices(True)

    def open_web(self):
        if self.stack.get_visible_child_name() == "chat":
            import workbench_server

            Gio.AppInfo.launch_default_for_uri(workbench_server.URL, None)
            return
        uri = self.web.get_uri() or WEB
        if uri.startswith(WEB):
            Gio.AppInfo.launch_default_for_uri(uri, None)

    def web_policy(self, view, decision, kind):
        if kind not in (
            Web.PolicyDecisionType.NAVIGATION_ACTION,
            Web.PolicyDecisionType.NEW_WINDOW_ACTION,
        ):
            return False
        nav = decision.get_navigation_action()
        uri = nav.get_request().get_uri()
        if uri.startswith(WEB) and kind == Web.PolicyDecisionType.NAVIGATION_ACTION:
            return False
        if uri == "about:blank":
            return False
        decision.ignore()
        if nav.is_user_gesture() and urlsplit(uri).scheme in ("http", "https"):
            Gio.AppInfo.launch_default_for_uri(uri, None)
        return True

    def account_policy(self, view, decision, kind):
        if kind not in (
            Web.PolicyDecisionType.NAVIGATION_ACTION,
            Web.PolicyDecisionType.NEW_WINDOW_ACTION,
        ):
            return False
        nav = decision.get_navigation_action()
        uri = nav.get_request().get_uri()
        if uri == "about:blank":
            return False
        decision.ignore()
        if nav.is_user_gesture() and uri.startswith("scitaste:"):
            action, _, name = uri[9:].partition("/")
            GLib.idle_add(self.dispatch, action, name)
        return True

    def tick(self):
        current = dc.selected()
        if not self.chat.session and current != self.chat.name:
            self.chat.name = current
            self.chat.account_label()
            if self.in_accounts():
                self.render()
        if (
            self.in_accounts()
            and (not self.last or time.monotonic() - self.last >= 300)
            and not self.get_window().get_state() & Gdk.WindowState.ICONIFIED
        ):
            self.refresh()
        return True

    def show_choice(self):
        # Change only the selected marker. Replacing the document would scroll to the top.
        manager = self.local.get_user_content_manager()
        manager.remove_all_style_sheets()
        name = self.chat.name
        if accounts.NAME.fullmatch(name):
            rule = 'a[href="scitaste:select/' + name + '"]'
            css = (
                rule
                + "{background:#e3f6ed!important;color:#146956!important;border-color:#c3e8d9!important}"
                + rule
                + '::after{content:"✓  默认账号"!important}'
            )
            manager.add_style_sheet(
                Web.UserStyleSheet.new(
                    css,
                    Web.UserContentInjectedFrames.TOP_FRAME,
                    Web.UserStyleLevel.USER,
                    None,
                    None,
                )
            )

    def render(self):
        self.show_choice()
        self.local.load_html(
            dashboard(
                self.rows, self.ok, self.reveal, self.stamp, self.busy, self.working, self.chat.name
            ),
            None,
        )

    def refresh(self):
        if self.busy or self.working:
            return
        self.busy = True
        try:
            names = api.aliases()
        except (OSError, ValueError):
            names = []
        if not self.rows:
            self.rows = [
                dict(name=n, state="查询中", windows=[], error="正在核对本地登录与剩余额度…")
                for n in names
            ]
        self.render()

        def load():
            url = None
            try:
                proxy = accounts.proxy_url()
                accounts.check_proxy(proxy)
                url = proxy
            except Exception:
                pass
            rows = []
            try:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    pending = {pool.submit(api.snapshot, n, url): n for n in names}
                    for task in as_completed(pending):
                        row = task.result()
                        rows.append(row)
                        if not self.stamp:
                            GLib.idle_add(self.partial, row)
                rows.sort(key=lambda r: names.index(r["name"]))
            except Exception:
                rows = []
            GLib.idle_add(self.loaded, rows, bool(url))

        threading.Thread(target=load, daemon=True).start()

    def partial(self, row):
        if self.busy:
            self.rows = [row if r["name"] == row["name"] else r for r in self.rows]
            self.render()

    def loaded(self, rows, ok):
        self.busy = False
        self.ok = ok
        self.rows = rows
        self.last = time.monotonic()
        if self.refresh_after:
            self.refresh_after = False
            self.refresh()
            return
        self.stamp = "更新于 " + time.strftime("%H:%M:%S")
        self.render()

    def notice(self, msg):
        d = Gtk.MessageDialog(transient_for=self, modal=True, buttons=Gtk.ButtonsType.OK, text=msg)
        d.run()
        d.destroy()

    def add_account(self):
        d = Gtk.Dialog(title="登录新的 Codex 账号", transient_for=self, modal=True)
        d.add_buttons(
            "取消", Gtk.ResponseType.CANCEL, "设备码登录", 1, "浏览器登录", Gtk.ResponseType.OK
        )
        d.set_default_response(Gtk.ResponseType.OK)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=18)
        box.add(Gtk.Label(label="给这个账号取一个本地别名", xalign=0))
        entry = Gtk.Entry(
            placeholder_text="例如 work 或 lab3", width_chars=38, activates_default=True
        )
        box.add(entry)
        hint = Gtk.Label(label="可继续添加多个账号。授权时请核对浏览器中的身份。", xalign=0)
        box.add(hint)
        d.get_content_area().add(box)
        d.show_all()
        try:
            while True:
                answer = d.run()
                if answer not in (Gtk.ResponseType.OK, 1):
                    return None
                name = entry.get_text().strip()
                if not accounts.NAME.fullmatch(name):
                    hint.set_text("请输入 1–32 个字母、数字、下划线或连字符，首位为字母或数字。")
                elif name in api.aliases():
                    hint.set_text("此别名已存在，请从对应账号卡片登录或换一个别名。")
                else:
                    return ("device" if answer == 1 else "login", name)
        finally:
            d.destroy()

    def confirm_logout(self, name):
        d = Gtk.MessageDialog(
            transient_for=self,
            modal=True,
            message_type=Gtk.MessageType.QUESTION,
            text=f"退出 Codex 账号「{name}」？",
        )
        text = "将清除此账号在本机的登录状态，保留别名与共用聊天。请先等相关任务结束。"
        d.add_buttons("取消", Gtk.ResponseType.CANCEL, "退出登录", Gtk.ResponseType.OK)
        d.set_default_response(Gtk.ResponseType.CANCEL)
        if name == accounts.DEFAULT:
            text += "\n\n这是 VS Code 原生账号。请输入 default 确认。"
            entry = Gtk.Entry(placeholder_text="default", margin=12)
            entry.connect(
                "changed",
                lambda e: d.set_response_sensitive(Gtk.ResponseType.OK, e.get_text() == name),
            )
            d.set_response_sensitive(Gtk.ResponseType.OK, False)
            d.get_content_area().add(entry)
        d.format_secondary_text(text)
        d.show_all()
        answer = d.run()
        d.destroy()
        return answer == Gtk.ResponseType.OK

    def dispatch(self, action, name):
        if not self.in_accounts():
            return
        if action == "chat":
            self.navigate("workspace")
            return
        if action == "tool":
            route = TOOLS.get(name, (None, None))[1]
            if route:
                self.navigate(route)
            return
        if action == "mask":
            self.reveal = not self.reveal
            self.render()
            return
        if self.working:
            return
        if action == "refresh":
            self.refresh()
            return
        if action == "add":
            choice = self.add_account()
            if not choice:
                return
            action, name = choice
        else:
            row = next((r for r in self.rows if r["name"] == name), None)
            if not row or name == accounts.DEFAULT:
                return
            allowed = {"已登录": ("code", "logout", "select"), "未登录": ("login", "device")}
            if action not in allowed.get(row["state"], ()):
                return
        if action == "select":
            try:
                self.chat.switch(name)
            except (OSError, ValueError, dc.ChatError):
                self.notice("无法保存聊天账号，请检查本机配置。")
                return
            self.show_choice()
            return
        if action == "logout":
            if any(p.session and p.active_name == name for p in [self.chat, *self.branches]):
                self.notice("该账号正在聊天，请等待当前操作完成。")
                return
            if not self.confirm_logout(name):
                return
        cwd = str(Path.home())
        args = [str(LAUNCH), action, name]
        if action == "device":
            args = [str(LAUNCH), "login", name, "--device"]
        terminal = action == "device"
        if terminal:
            args = (
                ["/usr/bin/gnome-terminal", "--working-directory=" + cwd]
                + (["--wait"] if action == "device" else [])
                + ["--"]
                + args
            )
        self.working = {
            "logout": "正在退出 ",
            "login": "请在代理窗口登录 ",
            "device": "请完成设备授权 ",
        }.get(action, "正在打开 ") + name
        self.render()

        def work():
            try:
                if terminal:
                    accounts.check_proxy(accounts.proxy_url())
                if action in ("login", "logout"):
                    rc = accounts.desktop_auth(action, name)
                else:
                    rc = subprocess.call(
                        args, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                    )
                msg = "" if not rc else "操作未完成，请检查代理、登录状态和原窗口。"
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                msg = (
                    str(error)
                    if isinstance(error, ValueError)
                    else "启动失败，请核对本机代理或工作目录。"
                )
            except Exception:
                msg = "账号操作未完成，请刷新后重试。"
            GLib.idle_add(self.finished, msg)

        threading.Thread(target=work, daemon=True).start()

    def finished(self, msg):
        self.working = False
        if msg:
            self.notice(msg)
        if self.busy:
            self.refresh_after = True
        else:
            self.refresh()


def activate(app):
    window = app.get_active_window() or Shell(app)
    window.present()


if __name__ == "__main__":
    os.umask(0o077)
    accounts.private(accounts.ROOT.parent, True)
    GLib.set_prgname("scitaste-desktop")
    GLib.set_application_name("SciTaste")
    app = Gtk.Application(application_id="local.scitaste.Desktop")
    app.connect("activate", activate)
    sys.exit(app.run(sys.argv))
