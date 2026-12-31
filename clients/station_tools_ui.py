"""Linux owner controls for tools used by the paired workbench."""

import os
import threading
from gi.repository import Gtk, GLib
from station_tools import Tools, DEFAULT_URL, VERSION, SetupError, validate, models
from station_manager import box, label, button


class Panel:
    def __init__(self, manager):
        self.manager = manager
        self.saved_url = ""
        self.tools = Tools(manager.access.root)
        self.busy = False
        self.view = box()
        self.codex = label("")
        card = box(True, card=True)
        card.pack_start(self.codex, True, True, 0)
        card.add(label("在桌面版资源管理中选择 Codex 账号。", "muted"))
        self.view.add(card)
        self.card = box(card=True)
        self.view.add(self.card)
        title = box(True)
        self.status = label("")
        title.pack_start(self.status, True, True, 0)
        self.install = button("安装 Qwen Code", self.install_runtime, True)
        title.add(self.install)
        self.card.add(title)
        self.hint = label("", "muted")
        self.card.add(self.hint)
        grid = Gtk.Grid(column_spacing=10, row_spacing=8)
        self.card.add(grid)
        self.url = Gtk.Entry(hexpand=True)
        self.url.set_placeholder_text("OpenAI 兼容接口地址")
        self.key = Gtk.Entry(visibility=False)
        self.key.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        self.model = Gtk.ComboBoxText.new_with_entry()
        self.name = self.model.get_child()
        for i, (text, widget) in enumerate(
            [("服务地址", self.url), ("API Key", self.key), ("默认模型", self.model)]
        ):
            caption = label(text)
            caption.set_mnemonic_widget(widget)
            grid.attach(caption, 0, i, 1, 1)
            grid.attach(widget, 1, i, 1, 1)
        grid.attach(button("百炼 · 北京", lambda: self.url.set_text(DEFAULT_URL)), 2, 0, 1, 1)
        self.fetch = button("获取模型", lambda: self.run("models"))
        grid.attach(self.fetch, 2, 2, 1, 1)
        self.default = Gtk.CheckButton(label="新配对默认使用 Qwen Code")
        self.card.add(self.default)
        self.card.add(
            label("仅限文字 · 工作区只读。密钥仅保存在本机，已配对设备按原权限访问。", "muted")
        )
        actions = box(True)
        self.card.add(actions)
        self.remove = button("移除密钥", self.forget)
        self.disable = button("停用", self.pause)
        self.test = button("测试连接", lambda: self.run("test"))
        self.save = button("保存并启用", lambda: self.run("save"), True)
        for b in (self.remove, self.disable, self.test, self.save):
            actions.add(b)
        self.feedback = manager.note
        self.url.connect("changed", self.change_url)
        self.view.add(
            label("网页和关联电脑可用。手机配对服务使用 --workbench-qwen 可复用此配置。", "muted")
        )

    def change_url(self, *_):
        self.key.set_text("")
        self.model.remove_all()
        self.key.set_placeholder_text(
            "留空沿用当前密钥" if self.url.get_text() == self.saved_url else "输入此地址对应的密钥"
        )

    def load(self):
        if self.busy:
            return
        self.card.set_sensitive(True)
        import linux_accounts as accounts

        try:
            accounts.binary()
            state = "已选择账号" if accounts.selected_account() else "请选择账号"
        except (ValueError, OSError):
            state = "未检测到 Codex 扩展"
        self.codex.set_text("Codex   ·   " + state)
        try:
            cfg = self.tools.read()
            self.saved_url = cfg.get("url", "")
            self.key.set_text("")
            self.url.set_text(self.saved_url or DEFAULT_URL)
            self.change_url()
            self.name.set_text(cfg.get("model", "qwen-plus"))
            self.default.set_active(cfg.get("default", False))
            installed = self.tools.installed()
            missing = self.tools.missing()
            self.install.set_visible(not installed)
            self.install.set_sensitive(not missing)
            enabled = cfg.get("enabled", False)
            self.remove.set_sensitive(bool(cfg))
            self.disable.set_sensitive(enabled)
            for action in (self.test, self.save):
                action.set_sensitive(installed and not missing)
            state = ("已启用" if enabled else "已停用") if cfg else "待配置"
            self.status.set_text("Qwen Code   ·   " + (state if installed else "未安装"))
            self.hint.set_text(
                "请先安装系统依赖 " + "、".join(missing)
                if missing
                else (
                    "版本 " + VERSION + "   ·   支持百炼和自定义 OpenAI 兼容接口"
                    if installed
                    else "独立安装，不修改全局 npm 或已有的千问登录。"
                )
            )
            if os.environ.get("SCITASTE_QWEN_HOME"):
                self.hint.set_text("已指定外部 Qwen 目录，工作站服务中的环境变量优先。")
        except Exception:
            self.status.set_text("Qwen Code   ·   无法读取配置")
            self.feedback.set_text("请检查工具目录和文件权限。")
            self.card.set_sensitive(False)

    def install_runtime(self):
        if self.manager.confirm(
            "安装 Qwen Code " + VERSION + "？", "从 npm 下载到本机专用目录，不需要管理员权限。"
        ):
            self.run("install")

    def pause(self):
        if self.manager.confirm("停用 Qwen Code？", "当前回复结束后生效，保留密钥和历史。"):
            try:
                self.tools.toggle(False)
            except (SetupError, OSError, ValueError):
                self.feedback.set_text("停用失败，请重新检查配置和文件权限。")
                return
            self.load()
            self.feedback.set_text("已停用。点击工作台顶部「刷新」即可更新列表。")

    def forget(self):
        if self.manager.confirm(
            "移除本机 API Key 并停用？",
            "保留历史文件。重新配置将使用新会话目录，不会撤销服务商的密钥。",
        ):
            try:
                self.tools.file.unlink(missing_ok=True)
            except OSError:
                self.feedback.set_text("移除失败，请检查文件权限。")
                return
            self.load()
            self.feedback.set_text("已移除本机配置。")

    def run(self, action):
        if self.busy:
            return
        url = self.url.get_text().strip().rstrip("/")
        key = self.key.get_text().strip()
        model = self.name.get_text().strip()
        default = self.default.get_active()
        if action != "install":
            try:
                cfg = self.tools.read()
                if not key and url == cfg.get("url"):
                    key = cfg["key"]
                validate(url, key, None if action == "models" else model)
            except SetupError as exc:
                self.feedback.set_text(str(exc))
                return
            except (OSError, ValueError, KeyError):
                self.feedback.set_text("无法读取当前配置，请重新打开 AI 工具检查。")
                return
            if action == "test" and not self.manager.confirm(
                "测试模型连接？", "向 " + url + " 发送简短测试消息，可能产生费用。"
            ):
                return
            if action == "save":
                detail = "已配对的设备将按原权限访问千问。"
                if cfg and (url, key, model) != (cfg["url"], cfg["key"], cfg["model"]):
                    detail += "更换配置将使用新的会话目录，旧记录留在原目录。"
                if not self.manager.confirm("启用 Qwen Code？", detail):
                    return
        self.busy = True
        self.card.set_sensitive(False)
        self.feedback.set_text(
            {
                "models": "正在获取模型…",
                "test": "正在启动沙箱并测试模型…",
                "install": "正在安装 Qwen Code…",
                "save": "正在保存…",
            }[action]
        )

        def worker():
            names = []
            reload = False
            try:
                if action == "models":
                    names = models(url, key)
                    result = "获取到 %d 个模型，可下拉选择或手填。" % len(names)
                elif action == "test":
                    self.tools.test(url, key, model)
                    result = "测试成功，已收到模型回复。"
                elif action == "install":
                    self.tools.install()
                    result = "安装成功，请填写服务配置。"
                    reload = True
                else:
                    self.tools.configure(url, key, model, default)
                    result = "已启用。请在当前回复结束后点击工作台顶部「刷新」。"
                    reload = True
            except SetupError as exc:
                result = str(exc)
            except Exception:
                result = "操作失败，请检查依赖、目录权限和网络。"
            GLib.idle_add(self.finish, result, names, reload)

        threading.Thread(target=worker, daemon=True).start()

    def finish(self, result, names, reload):
        if self.manager.dead:
            return
        self.busy = False
        self.card.set_sensitive(True)
        if reload:
            fields = (
                self.url.get_text(),
                self.key.get_text(),
                self.name.get_text(),
                self.default.get_active(),
            )
            installing = self.install.get_visible()
            self.load()
            if installing:
                self.url.set_text(fields[0])
                self.key.set_text(fields[1])
                self.name.set_text(fields[2])
                self.default.set_active(fields[3])
        if names:
            current = self.name.get_text()
            self.model.remove_all()
            for name in names:
                self.model.append_text(name)
            self.model.set_active(names.index(current) if current in names else 0)
        if self.manager.stack.get_visible_child_name() == "tools":
            self.feedback.set_text(result)
