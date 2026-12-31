"""Native GTK conversation surface. All text is rendered as text, never HTML."""

import base64
import threading
from datetime import datetime
from pathlib import Path
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Pango, GdkPixbuf
import desktop_accounts as api
import desktop_chat as dc

STYLE = b"""
#conversation,#conversation label {color:#352443;font-family:"Noto Sans CJK SC";font-size:14px;}
#conversation {background:#fff;}
#conversation #rail,#conversation #rail list,#conversation #rail viewport {background:#f6f4fb;}
#conversation button,#conversation entry {background:white;color:#513973;border-radius:10px;border:1px solid #e1dbea;box-shadow:none;padding:7px 12px;text-shadow:none;}
#conversation button:hover {background:#eee7fa;}
#conversation button#primary {background:#6940b1;color:white;font-weight:bold;border-color:#6940b1;}
#conversation button#primary label {color:white;}
#conversation #rail button#primary label {color:white;}
#conversation button#primary:hover {background:#533093;}
#conversation button:disabled {opacity:.55;}
#conversation #rail row {padding:8px 10px;border-radius:10px;margin:2px 6px;}
#conversation #rail row:hover {background:#eee8f7;}
#conversation #rail row:selected {background:#e7dcfa;}
#conversation label#hint {color:#786e86;font-size:12px;}
#conversation label#heading {font-weight:bold;font-size:17px;}
#conversation label#hero {font-weight:bold;font-size:25px;}
#conversation #compose {border:1px solid #dcd1ec;border-radius:17px;background:#fff;box-shadow:0 3px 14px alpha(#352443,.06);}
#conversation textview,#conversation textview text {color:#30263e;background:white;font-size:15px;caret-color:#6940b1;}
#conversation textview text selection {background:#d6bffa;color:#352443;}
#conversation #rail row label {font-size:13px;}
#conversation #rail row label#hint {font-size:11px;}
"""


def label(text, style=""):
    w = Gtk.Label(label=text, xalign=0)
    w.set_name(style)
    w.set_ellipsize(Pango.EllipsizeMode.END)
    return w


def button(text, fn, primary=False):
    w = Gtk.Button(label=text)
    if primary:
        w.set_name("primary")
    w.connect("clicked", lambda *_: fn())
    return w


def col(gap=8, margin=0):
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=gap, margin=margin)


def scroll(widget):
    s = Gtk.ScrolledWindow()
    s.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    s.add(widget)
    return s


def picture(path):
    path = Path(path)
    if not path.is_file() or path.stat().st_size > 25 * 1024 * 1024:
        raise ValueError()
    fmt, w, h = GdkPixbuf.Pixbuf.get_file_info(str(path))
    if not fmt or fmt.get_name() not in ("png", "jpeg", "webp") or not 0 < w * h <= 50000000:
        raise ValueError()
    size = min(1600, max(w, h))
    pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(
        str(path), size, size, True
    ).apply_embedded_orientation()
    for quality in ("88", "74", "56"):
        ok, data = pix.save_to_bufferv("jpeg", ["quality"], [quality])
        if ok and len(data) <= 1200000:
            return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii")
    raise ValueError()


class Conversation(Gtk.Box):
    def __init__(self, shell, icon):
        super().__init__()
        self.shell = shell
        self.icon = icon
        self.set_name("conversation")
        css = Gtk.CssProvider()
        css.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.name = dc.selected()
        self.tid = self.base = self.cursor = ""
        self.cwd = str(Path.home())
        self.session = None
        self.loading = False
        self.valid = True
        self.model = self.effort = ""
        self.generation = 0
        self.pictures = []
        self.picture_drafts = {}
        self.disposed = self.picture_busy = False
        self.connect("destroy", lambda *_: setattr(self, "disposed", True))
        self.drafts = {}
        self.draft_timer = 0
        self.transient_branch = False
        self.messages = []
        self.live = ""
        self.active_name = ""
        self.follow = True
        self.rail = col(6)
        self.rail.set_name("rail")
        self.rail.set_size_request(252, -1)
        self.pack_start(self.rail, False, False, 0)
        head = col(10, 14)
        self.rail.pack_start(head, False, False, 0)
        self.start = button("＋  新建对话", self.new, True)
        head.add(self.start)
        self.search = Gtk.SearchEntry(placeholder_text="搜索对话或项目")
        head.add(self.search)
        head.add(label("最近对话", "hint"))
        self.list = Gtk.ListBox()
        self.list.set_activate_on_single_click(True)
        self.list.set_filter_func(lambda row: self.search.get_text().casefold() in row.search)
        self.search.connect("search-changed", lambda *_: self.list.invalidate_filter())
        self.list.connect("row-activated", lambda _, row: self.open(row.data))
        self.rail.pack_start(scroll(self.list), True, True, 0)
        resources = button("资源管理  ›", lambda: shell.navigate("accounts"))
        resources.set_margin_start(14)
        resources.set_margin_end(14)
        resources.set_margin_bottom(14)
        self.rail.pack_end(resources, False, False, 0)
        body = col(0)
        self.pack_start(body, True, True, 0)
        top = Gtk.Box(spacing=10, margin=16)
        body.pack_start(top, False, False, 0)
        self.title = label("新对话", "heading")
        top.pack_start(self.title, True, True, 5)
        self.account = button("", lambda: shell.navigate("accounts"))
        self.account.set_tooltip_text("资源管理 → 账号管理")
        self.account_label()
        top.pack_end(self.account, False, False, 2)
        body.pack_start(Gtk.Separator(), False, False, 0)
        self.stack = Gtk.Stack()
        body.pack_start(self.stack, True, True, 0)
        intro = col(12)
        intro.set_valign(Gtk.Align.CENTER)
        intro.set_halign(Gtk.Align.CENTER)
        intro.add(
            Gtk.Image.new_from_pixbuf(
                GdkPixbuf.Pixbuf.new_from_file_at_scale(str(icon), 88, 100, True)
            )
        )
        for text, kind in [
            ("今天想研究什么？", "hero"),
            ("新建对话，或从左侧选择一段聊天继续。", "hint"),
        ]:
            w = label(text, kind)
            w.set_xalign(0.5)
            intro.add(w)
        self.stack.add_named(intro, "intro")
        timeline = col(4)
        self.older = button("查看更早消息", lambda: self.read(True))
        self.older.set_halign(Gtk.Align.CENTER)
        self.older.set_no_show_all(True)
        timeline.pack_start(self.older, False, False, 4)
        self.transcript = Gtk.TextView(
            editable=False,
            cursor_visible=False,
            wrap_mode=Gtk.WrapMode.WORD_CHAR,
            left_margin=32,
            right_margin=32,
            top_margin=12,
            bottom_margin=18,
            pixels_below_lines=4,
        )
        self.buffer = self.transcript.get_buffer()
        self.buffer.create_tag("user", foreground="#6940b1", weight=700, pixels_above_lines=12)
        self.buffer.create_tag("assistant", foreground="#137563", weight=700, pixels_above_lines=12)
        self.buffer.create_tag("info", foreground="#796d87", scale=0.91)
        self.scroller = scroll(self.transcript)
        timeline.pack_start(self.scroller, True, True, 0)
        self.fork = button("从当前进度分支", self.fork_dialog)
        self.fork.set_halign(Gtk.Align.START)
        self.fork.set_margin_start(32)
        self.fork.set_no_show_all(True)
        timeline.pack_start(self.fork, False, False, 0)
        actions = Gtk.Box(spacing=4, margin_end=14)
        for title, action in (
            ("回到最新", self.jump_latest),
            ("编辑上条", lambda: self.reuse("edit")),
            ("复制回复", lambda: self.reuse("copy")),
            ("引用回复", lambda: self.reuse("quote")),
        ):
            actions.pack_end(button(title, action), False, False, 0)
        timeline.pack_start(actions, False, False, 3)
        self.transcript.connect("populate-popup", self.message_menu)
        self.message_ranges = []
        self.stack.add_named(timeline, "thread")
        foot = col(8, 18)
        body.pack_end(foot, False, False, 0)
        self.note = label("", "hint")
        foot.add(self.note)
        panel = col(7)
        panel.set_name("compose")
        foot.add(panel)
        inner = col(9, 12)
        panel.add(inner)
        self.editor = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, accepts_tab=False)
        self.editor.set_left_margin(5)
        self.editor.connect("key-press-event", self.key)
        area = scroll(self.editor)
        area.set_size_request(-1, 70)
        inner.add(area)
        self.chips = Gtk.Box(spacing=3)
        self.chips.set_no_show_all(True)
        inner.add(self.chips)
        controls = Gtk.Box(spacing=8)
        self.attach = button("附件", self.add_pictures)
        self.model_button = button("跟随会话", self.choose_model)
        controls.pack_start(self.attach, False, False, 0)
        controls.pack_start(self.model_button, False, False, 0)
        inner.add(controls)
        self.folder = button("选择目录", self.choose_folder)
        controls.pack_start(self.folder, False, False, 0)
        self.directory = label("", "hint")
        controls.pack_start(self.directory, True, True, 0)
        self.send = button("发送  ↵", self.submit, True)
        controls.pack_end(self.send, False, False, 0)
        self.reload_list()
        self.reset_view()
        self.editor.get_buffer().connect("changed", self.draft_changed)
        self.connect("destroy", self.flush_draft)

    def tool_task(self, work, apply):
        stamp = (self.generation, self.tid, self.name)

        def finish(result, error):
            if self.disposed or stamp != (self.generation, self.tid, self.name):
                return
            if error:
                self.set_note(error)
            else:
                apply(result)

        def worker():
            try:
                value = work()
            except dc.ChatError as exc:
                GLib.idle_add(finish, None, str(exc))
            except Exception:
                GLib.idle_add(finish, None, "读取失败，请核对账号和连接后重试")
            else:
                GLib.idle_add(finish, value, "")

        threading.Thread(target=worker, daemon=True).start()

    def choose_model(self):
        name = self.name

        def query():
            with dc.Session(name, lambda *_: None) as reader:
                return reader.models()

        self.set_note("正在读取可用模型…")
        self.tool_task(query, self.model_dialog)

    def model_dialog(self, rows):
        d = Gtk.Dialog(title="模型与思考深度", transient_for=self.get_toplevel(), modal=True)
        d.add_buttons("取消", Gtk.ResponseType.CANCEL, "应用", Gtk.ResponseType.OK)
        box = d.get_content_area()
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        box.set_spacing(8)
        box.add(Gtk.Label(label="从下一轮生效，不改变当前任务", margin=10))
        models = Gtk.ComboBoxText()
        efforts = Gtk.ComboBoxText()
        models.append("", "跟随会话")
        by_id = {row["model"]: row for row in rows}
        for row in rows:
            models.append(row["model"], row["name"])

        def update(*_):
            efforts.remove_all()
            efforts.append("", "使用模型默认深度")
            selected = models.get_active_id()
            for e in by_id.get(selected, {}).get("efforts", []):
                efforts.append(e, e)
            if selected != self.model or not efforts.set_active_id(self.effort):
                efforts.set_active(0)
            efforts.set_sensitive(bool(selected))

        models.connect("changed", update)
        if not models.set_active_id(self.model):
            models.set_active(0)
        box.add(models)
        box.add(efforts)
        d.show_all()
        if d.run() == Gtk.ResponseType.OK:
            self.model = models.get_active_id() or ""
            self.effort = efforts.get_active_id() or ""
            self.model_label()
        d.destroy()
        self.set_note("本对话从下一条消息开始使用所选模型")

    def model_label(self):
        self.model_button.set_label(
            " · ".join(filter(None, [self.model, self.effort])) + " ▾"
            if self.model
            else "跟随会话 ▾"
        )
        self.model_button.get_child().set_max_width_chars(19)
        self.model_button.get_child().set_ellipsize(Pango.EllipsizeMode.MIDDLE)

    def add_pictures(self):
        d = Gtk.FileChooserDialog(
            title="添加图片或文本",
            transient_for=self.get_toplevel(),
            action=Gtk.FileChooserAction.OPEN,
        )
        d.add_buttons("取消", Gtk.ResponseType.CANCEL, "添加", Gtk.ResponseType.OK)
        d.set_select_multiple(True)
        f = Gtk.FileFilter()
        f.set_name("图片或 UTF-8 文本")
        for ext in ("txt", "md", "csv", "json", "log", "py", "tex"):
            f.add_pattern("*." + ext)
        for mime in ("image/png", "image/jpeg", "image/webp"):
            f.add_mime_type(mime)
        d.add_filter(f)
        paths = d.get_filenames() if d.run() == Gtk.ResponseType.OK else []
        d.destroy()
        if not paths:
            return
        texts = []
        images = []
        for name in paths:
            path = Path(name)
            if path.suffix.lower() not in (".txt", ".md", ".csv", ".json", ".log", ".py", ".tex"):
                images.append(name)
                continue
            try:
                if not path.is_file() or path.stat().st_size > 192000:
                    raise ValueError()
                value = path.read_text(encoding="utf-8")
                if "\x00" in value:
                    raise ValueError()
                texts.append(f"【附件 · {path.name}】\n{value}")
            except (ValueError, OSError):
                return self.set_note("请使用较小的 UTF-8 文本文件")
        if len(images) + len(self.pictures) > 6:
            return self.set_note("最多添加六张图片")
        if texts:
            draft = "\n\n".join(filter(None, [self.draft(), *texts]))
            if len(draft) > 64000:
                return self.set_note("正文和附件合计超过 64000 字符")
            self.editor.get_buffer().set_text(draft)
        paths = images
        if not paths:
            return

        def prepare():
            try:
                return [(Path(path).name, picture(path)) for path in paths]
            except Exception:
                return []

        def add(batch):
            self.picture_busy = False
            self.controls()
            if not batch:
                return self.set_note("图片无法读取或尺寸过大，请重新选择")
            if (
                len(batch) + len(self.pictures) > 6
                or sum(len(x[1]) for x in self.pictures + batch) > 1600300
            ):
                self.set_note("图片合计过大，请减少张数或降低分辨率")
            else:
                self.pictures.extend(batch)
                self.draw_pictures()
                self.set_note("图片只随下一条新消息发送")
            self.controls()

        self.picture_busy = True
        self.controls()
        pending = self.pictures

        def finish(batch):
            if not self.disposed and self.pictures is pending:
                add(batch)

        threading.Thread(target=lambda: GLib.idle_add(finish, prepare()), daemon=True).start()

    def draw_pictures(self):
        for w in self.chips.get_children():
            w.destroy()
        for item in self.pictures:
            b = Gtk.Button()
            pix = GdkPixbuf.PixbufLoader.new_with_type("jpeg")
            pix.set_size(42, 42)
            pix.write(base64.b64decode(item[1].split(",", 1)[1]))
            pix.close()
            b.set_image(Gtk.Image.new_from_pixbuf(pix.get_pixbuf()))
            b.set_tooltip_text(item[0] + " · 点击移除")
            b.connect("clicked", lambda _, v=item: self.remove_picture(v))
            self.chips.add(b)
            b.show_all()
        self.chips.set_visible(bool(self.pictures))

    def remove_picture(self, item):
        self.pictures.remove(item)
        self.draw_pictures()

    def draft_path(self):
        import hashlib

        key = "codex/" + (self.tid or "new/" + self.cwd)
        return dc.accounts.ROOT / ".desktop-drafts" / hashlib.sha256(key.encode()).hexdigest()

    def draft_changed(self, *_):
        if self.draft_timer:
            GLib.source_remove(self.draft_timer)
        self.draft_timer = GLib.timeout_add(400, self.flush_draft)

    def flush_draft(self, *_):
        if self.draft_timer:
            GLib.source_remove(self.draft_timer)
            self.draft_timer = 0
        if self.transient_branch:
            return False
        path = self.draft_path()
        text = self.draft()
        try:
            if text:
                dc.accounts.private(path.parent, True)
                dc.transcript.atomic(path, text)
            else:
                path.unlink(missing_ok=True)
        except (OSError, ValueError):
            self.set_note("草稿保存失败，请先复制文字")
        return False

    def account_label(self):
        self.account.set_label("Codex  ·  " + (self.name or "选择账号") + "  ▾")

    def switch(self, name):
        if self.pictures or self.picture_busy:
            self.set_note("切换账号前请先处理图片")
            return
        dc.select(name)
        self.model = self.effort = ""
        self.model_label()
        self.name = name
        self.account_label()
        self.set_note(
            ("本轮仍使用 " + self.active_name + "。" if self.session and not self.loading else "")
            + "下一条消息将使用 "
            + name
        )
        if self.tid and not self.valid and not self.session:
            self.read()

    def set_note(self, text):
        self.note.set_text(text)
        self.note.set_tooltip_text(text)

    def draft(self):
        b = self.editor.get_buffer()
        return b.get_text(*b.get_bounds(), True)

    def reload_list(self):
        for row in self.list.get_children():
            self.list.remove(row)
        try:
            items = api.chats()
        except Exception:
            items = []
        for data in items:
            tid, title, cwd, updated = data
            row = Gtk.ListBoxRow()
            row.data = data
            row.search = (title + " " + cwd).casefold()
            item = col(3)
            t = label(" ".join(title.split())[:130])
            t.set_max_width_chars(21)
            item.add(t)
            sub = label(
                datetime.fromtimestamp(updated).strftime("%m-%d %H:%M") + "   " + Path(cwd).name,
                "hint",
            )
            sub.set_max_width_chars(24)
            item.add(sub)
            row.add(item)
            self.list.add(row)
            if tid == self.tid:
                self.list.select_row(row)
        self.list.show_all()

    def reset_view(self):
        self.generation += 1
        self.model = self.effort = ""
        self.model_label()
        self.pictures = self.picture_drafts.pop((self.name, self.draft_path()), [])
        self.draw_pictures()
        self.messages = []
        self.base = self.cursor = self.live = ""
        self.valid = not self.tid
        self.directory.set_text(self.cwd)
        self.directory.set_tooltip_text(self.cwd)
        try:
            text = self.draft_path().read_text()
        except OSError:
            text = self.drafts.get(self.draft_path(), "")
        self.editor.get_buffer().set_text(text)
        self.set_note("Enter 发送　·　Shift + Enter 换行　·　只读沙箱，额外权限逐次确认")
        self.draw_messages()
        self.controls()

    def choose_folder(self):
        d = Gtk.FileChooserDialog(
            title="选择新对话工作目录",
            transient_for=self.shell,
            action=Gtk.FileChooserAction.SELECT_FOLDER,
        )
        d.add_buttons("取消", Gtk.ResponseType.CANCEL, "选择", Gtk.ResponseType.OK)
        d.set_current_folder(self.cwd)
        if d.run() == Gtk.ResponseType.OK:
            self.flush_draft()
            self.cwd = d.get_filename()
            self.draft_changed()
            self.directory.set_text(self.cwd)
            self.directory.set_tooltip_text(self.cwd)
        d.destroy()

    def new(self):
        if self.session:
            return
        self.flush_draft()
        if self.pictures:
            self.picture_drafts[self.name, self.draft_path()] = self.pictures
        self.drafts[self.draft_path()] = self.draft()
        self.tid = ""
        self.cwd = str(Path.home())
        self.title.set_text("新对话")
        self.list.unselect_all()
        self.reset_view()
        self.editor.grab_focus()

    def open(self, data):
        if self.session:
            return
        self.flush_draft()
        if self.pictures:
            self.picture_drafts[self.name, self.draft_path()] = self.pictures
        self.drafts[self.draft_path()] = self.draft()
        self.tid, title, self.cwd, _ = data
        self.title.set_text(" ".join(title.split())[:120])
        self.reset_view()
        self.read()

    def fork_dialog(self):
        if not self.session or self.loading or not self.base:
            return
        turn = self.base
        progress = self.live
        dialog = Gtk.Dialog(title="从当前进度分支", transient_for=self.get_toplevel(), modal=True)
        dialog.add_button("取消", Gtk.ResponseType.CANCEL)
        dialog.add_button("创建并发送", Gtk.ResponseType.OK)
        box = dialog.get_content_area()
        box.set_margin_start(18)
        box.set_margin_end(18)
        box.set_spacing(12)
        box.add(label("原任务会继续。分支在新窗口打开，共用工作目录。", "hint"))
        if progress:
            quote = label(" ".join(progress.split()), "info")
            quote.set_max_width_chars(46)
            box.add(quote)
        entry = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR)
        area = scroll(entry)
        area.set_size_request(460, 120)
        box.add(area)
        buf = entry.get_buffer()

        def validate(*_):
            size = len(buf.get_text(*buf.get_bounds(), True).strip())
            dialog.set_response_sensitive(
                Gtk.ResponseType.OK, 0 < size and size + len(progress) + 40 <= 64000
            )

        buf.connect("changed", validate)
        validate()
        dialog.show_all()
        entry.grab_focus()
        accept = dialog.run() == Gtk.ResponseType.OK
        message = buf.get_text(*buf.get_bounds(), True).strip()
        dialog.destroy()
        if accept and message:
            if self.base != turn:
                self.set_note("原会话轮次已变化，请从最新进度创建分支")
                return
            self.spawn_branch(message, progress)

    def spawn_branch(self, message, progress):
        win = Gtk.Window(title="SciTaste · 对话分支")
        win.set_default_size(1040, 740)
        pane = Conversation(self.shell, self.icon)
        self.shell.branches.add(pane)
        win.connect("destroy", lambda *_: self.shell.branches.discard(pane))
        win.connect("delete-event", lambda *_: pane.session is not None)
        win.add(pane)
        pane.transient_branch = True
        pane.tid, pane.cwd, pane.base = self.tid, self.cwd, self.base
        pane.name = self.active_name
        pane.account_label()
        pane.messages = list(self.messages)
        if progress:
            message += "\n\n【原会话的未完成回复，仅供参考】\n" + progress
        pane.title.set_text("对话分支")
        pane.directory.set_text(self.cwd)
        pane.editor.get_buffer().set_text(message)
        pane.valid = False
        win.show_all()
        pane.draw_messages()
        pane.begin("fork", message)
        return pane

    def controls(self):
        free = self.session is None
        self.fork.set_visible(
            not free
            and not self.loading
            and bool(self.session.turn)
            and self.session.turn == self.base
        )
        self.chips.set_sensitive(free and not self.picture_busy)
        self.attach.set_sensitive(free and not self.picture_busy)
        self.model_button.set_sensitive(free)
        free = free and not self.picture_busy
        self.start.set_sensitive(free)
        self.list.set_sensitive(free)
        self.folder.set_sensitive(free and not self.tid and not self.pictures)
        self.older.set_sensitive(free)
        self.editor.set_editable(free)
        self.send.set_label("发送  ↵" if free else ("读取中" if self.loading else "停止"))
        self.send.set_sensitive(
            not self.picture_busy and (self.valid if free else not self.loading)
        )

    def draw_messages(self):
        self.older.set_visible(bool(self.cursor))
        self.stack.set_visible_child_name("thread" if self.tid or self.messages else "intro")
        self.buffer.set_text("")
        self.message_ranges.clear()
        for role, text in self.messages:
            if role in ("user", "assistant"):
                self.buffer.insert_with_tags_by_name(
                    self.buffer.get_end_iter(), ("你" if role == "user" else "Codex") + "\n", role
                )
                start = self.buffer.get_char_count()
                self.message_ranges.append((start, start + len(text), role, text))
            if role in ("info", "progress", "partial"):
                self.buffer.insert_with_tags_by_name(
                    self.buffer.get_end_iter(), text + "\n", "info"
                )
            else:
                self.buffer.insert(self.buffer.get_end_iter(), text + "\n")
        self.live_start = self.buffer.get_char_count()
        self.follow = True
        GLib.idle_add(self.bottom)

    def jump_latest(self):
        self.follow = True
        self.bottom()

    def message_menu(self, view, menu):
        bounds = self.buffer.get_selection_bounds()
        if not bounds or not isinstance(menu, Gtk.Menu):
            return
        left, right = bounds
        for start, end, role, text in self.message_ranges:
            if start <= left.get_offset() < right.get_offset() <= end:
                value = self.buffer.get_text(left, right, False)
                item = Gtk.MenuItem(label="引用选中文字")
                item.connect("activate", lambda _: self.reuse("quote", role, value))
                menu.prepend(item)
                item.show()
                return

    def reuse(self, action, role=None, value=None):
        if value is None:
            role = "user" if action == "edit" else "assistant"
            value = next((s for r, s in reversed(self.messages) if r == role), "")
        if not value:
            return self.set_note("暂无可用消息")
        if action == "copy":
            self.get_clipboard(Gdk.SELECTION_CLIPBOARD).set_text(value, -1)
            return self.set_note("已复制回复")
        if self.session or not self.editor.get_editable():
            return self.set_note("请等当前操作完成")
        draft = self.draft()
        if action == "quote":
            if draft.startswith("【引用 · "):
                return self.set_note("草稿中已有引用")
            if len(value.encode("utf-16-le")) > 12000:
                return self.set_note("引用过长，请选中一段文字后右键引用")
            who = "我的消息" if role == "user" else "AI 回复"
            quoted = value.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\n> ")
            value = f"【引用 · {who}，仅作上下文】\n> {quoted}\n\n【本次消息】\n{draft}"
        elif draft and draft != value:
            return self.set_note("请先处理输入框中的草稿")
        buf = self.editor.get_buffer()
        buf.set_text(value)
        buf.place_cursor(buf.get_end_iter())
        self.editor.grab_focus()
        self.set_note("已放入输入框，确认后发送")

    def bottom(self):
        if self.follow:
            self.transcript.scroll_to_iter(self.buffer.get_end_iter(), 0, True, 0, 1)
        return False

    def key(self, w, e):
        if (
            e.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter)
            and not e.state & Gdk.ModifierType.SHIFT_MASK
        ):
            if not self.session:
                self.submit()
            return True
        return False

    def submit(self):
        if self.picture_busy:
            return
        if self.session:
            self.session.stop.set()
            self.set_note("正在请求停止…")
            return
        text = self.draft().strip()
        if not text or not self.valid:
            return
        if text.startswith("【引用 · ") and text.endswith("\n\n【本次消息】"):
            return self.set_note("请填写本次消息")
        self.begin("send", text)

    def read(self, older=False):
        if self.session:
            return
        if not self.tid:
            self.reload_list()
            return
        self.begin("older" if older else "read", "")

    def begin(self, kind, text):
        if self.shell.working:
            self.set_note("请先完成账号操作")
            return
        self.loading = kind not in ("send", "fork")
        selected = dc.selected()
        if selected != self.name and self.pictures:
            return self.set_note("账号已变化，请先移除图片并重新确认账号")
        if selected != self.name:
            self.model = self.effort = ""
            self.model_label()
            self.name = selected
            self.account_label()
        self.active_name = self.name
        if not self.loading:
            self.flush_draft()
        self.submitted_path = self.draft_path()
        self.set_note("正在读取对话…" if self.loading else "正在验证代理和账号…")
        session = dc.Session(
            self.name, lambda key, val: GLib.idle_add(self.event, session, key, val)
        )
        session.model, session.effort = self.model, self.effort
        session.pictures = tuple(url for _, url in self.pictures)
        self.session = session
        self.controls()
        tid, cwd, base, cursor = self.tid, self.cwd, self.base, self.cursor

        def run():
            error = ""
            try:
                with session:
                    if kind in ("send", "fork"):
                        session.chat(tid, cwd, base, text, branch=kind == "fork")
                    else:
                        page = session.history(tid, cwd, cursor if kind == "older" else "")
                        GLib.idle_add(self.event, session, kind, page)
            except dc.ChatError as exc:
                error = str(exc)
            except Exception:
                error = (
                    "发送结果未确认，请刷新历史，未自动重发"
                    if session.started
                    else "暂时无法访问原对话，请检查登录、代理及会话状态后刷新"
                )
            GLib.idle_add(self.done, session, error)

        threading.Thread(target=run, daemon=True).start()

    def event(self, session, key, val):
        if session is not self.session:
            return
        if key in ("read", "older"):
            rows, self.cursor, head = val
            if key == "read":
                self.messages = rows
                self.base = head
                self.valid = True
            else:
                self.messages = rows + self.messages
            self.draw_messages()
            if key == "older":
                self.follow = False
                self.transcript.scroll_to_iter(self.buffer.get_start_iter(), 0, True, 0, 0)
            self.set_note("已读取原对话　·　Enter 发送，Shift + Enter 换行")
        elif key == "thread":
            if not self.tid:
                self.drafts.pop(self.submitted_path, None)
                self.title.set_text(self.draft()[:60].replace("\n", " "))
            self.tid = val
        elif key == "accepted":
            if not self.transient_branch:
                try:
                    self.submitted_path.unlink(missing_ok=True)
                except OSError:
                    pass
            self.transient_branch = False
            self.base = val
            self.valid = True
            self.controls()
            self.messages.append(
                ("user", self.draft().strip() + "\n[图片]" * len(session.pictures))
            )
            self.pictures = []
            self.draw_pictures()
            self.drafts.pop(self.submitted_path, None)
            self.editor.get_buffer().set_text("")
            self.draw_messages()
            self.set_note("正在回复　·　" + self.active_name)
        elif key == "progress":
            self.set_note(val[-1][1].split("\n")[0][:70])
        elif key == "partial":
            self.live = val
            if not getattr(self, "paint_id", 0):
                self.paint_id = GLib.timeout_add(65, self.paint, session)
        elif key == "reply":
            self.live = ""
            self.messages.append(("assistant", val))
            self.draw_messages()
            self.set_note("回复完成　·　" + self.active_name)
        elif key == "request":
            self.prompt(session, *val)

    def paint(self, session):
        self.paint_id = 0
        if session is not self.session or not self.live:
            return False
        adj = self.scroller.get_vadjustment()
        self.follow = adj.get_upper() - adj.get_value() - adj.get_page_size() < 80
        buf = self.buffer
        buf.delete(buf.get_iter_at_offset(self.live_start), buf.get_end_iter())
        buf.insert_with_tags_by_name(buf.get_end_iter(), "Codex\n", "assistant")
        buf.insert(buf.get_end_iter(), self.live)
        GLib.idle_add(self.bottom)
        return False

    def prompt(self, session, key, method, p):
        if self.shell.stack.get_visible_child_name() != "chat":
            self.shell.navigate("workspace")
        if method == "item/tool/requestUserInput":
            answers = {}
            for q in p.get("questions", []):
                d = Gtk.Dialog(title="Codex 提问", transient_for=self.shell, modal=True)
                d.add_buttons("取消", Gtk.ResponseType.CANCEL, "回答", Gtk.ResponseType.OK)
                entry = Gtk.Entry(margin=12)
                entry.set_visibility(not q.get("isSecret", False))
                d.get_content_area().add(
                    Gtk.Label(label=q.get("question", ""), wrap=True, max_width_chars=60, margin=12)
                )
                d.get_content_area().add(entry)
                d.show_all()
                result = d.run()
                text = entry.get_text()
                d.destroy()
                if result != Gtk.ResponseType.OK:
                    answers = {}
                    break
                answers[q["id"]] = {"answers": [text]}
            reply = dict(answers=answers)
        else:
            d = Gtk.MessageDialog(transient_for=self.shell, modal=True, text="允许本次操作？")
            d.format_secondary_text(
                "\n".join(
                    filter(
                        None,
                        [p.get("reason"), p.get("cwd") or self.cwd, p.get("command") or "修改文件"],
                    )
                )
            )
            d.add_buttons("拒绝", Gtk.ResponseType.CANCEL, "允许一次", Gtk.ResponseType.OK)
            d.set_default_response(Gtk.ResponseType.CANCEL)
            reply = dict(decision="accept" if d.run() == Gtk.ResponseType.OK else "decline")
            d.destroy()
        if session is self.session:
            session.respond(key, reply)

    def done(self, session, error):
        if session is not self.session:
            return
        self.session = None
        if error:
            self.set_note(error)
            if session.started:
                if self.live:
                    self.messages.append(("partial", self.live))
                self.messages.append(("info", error))
                self.live = ""
                self.draw_messages()
                self.valid = False
        if not self.loading:
            self.reload_list()
        self.controls()
        self.editor.grab_focus()
