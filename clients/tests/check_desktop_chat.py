from unittest.mock import patch
import desktop_chat as dc
from pathlib import Path
import tempfile
import linux_accounts as a
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json

hold = threading.Event()
received = threading.Event()


class Reply(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        Reply.last = json.loads(body)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        if hold.is_set() and b"BRANCH_TEST" not in body:
            received.set()
            for _ in range(120):
                if not hold.is_set():
                    break
                time.sleep(0.1)
            return
        for event in [
            dict(type="response.created", response=dict(id="resp_1")),
            dict(
                type="response.output_item.done",
                item=dict(
                    type="message",
                    id="msg_1",
                    role="assistant",
                    content=[dict(type="output_text", text="mock-reply")],
                ),
            ),
            dict(
                type="response.completed", response=dict(id="resp_1", status="completed", output=[])
            ),
        ]:
            self.wfile.write(("data: " + json.dumps(event) + "\n\n").encode())


mock = ThreadingHTTPServer(("127.0.0.1", 0), Reply)
threading.Thread(target=mock.serve_forever, daemon=True).start()


with tempfile.TemporaryDirectory(dir=a.ROOT.parent) as tmp, patch.object(
    a, "status", return_value="已登录"
), patch.object(a, "proxied"):
    a.ROOT = Path(tmp)
    a.SHARED = a.ROOT / "original"
    a.SHARED.mkdir()
    second, _ = a.profile("second", True)
    for home in [a.SHARED, second, a.profile("first", True)[0]]:
        (home / "config.toml").write_text(f"""
cli_auth_credentials_store = "file"
model_provider = "localtest"
model = "test"
[model_providers.localtest]
name = "localtest"
base_url = "http://127.0.0.1:{mock.server_port}/v1"
wire_api = "responses"
""")
    events = []

    def on(k, d):
        events.append((k, d))
        print(k, str(d)[:45])

    with dc.Session("default", on) as client:
        client.chat("", tmp, "", "alpha")
        tid = client.tid
        first = client.turn
    dc.select("second")
    with dc.Session(dc.selected(), on) as client:
        rows, _, head = client.history(tid, tmp)
        print(rows)
        assert head == first and rows[-1][1] == "mock-reply"
        client.chat(tid, tmp, head, "beta")
    with dc.Session("default", on) as client:
        rows, _, head = client.history(tid, tmp)
        print(rows)
        assert [x[1] for x in rows] == ["alpha", "mock-reply", "beta", "mock-reply"]
    import time
    from scitaste_desktop import Shell, GLib, api

    ctx = GLib.MainContext.default()

    def pump(until):
        start = time.monotonic()
        while not until():
            assert time.monotonic() - start < 20
            ctx.iteration(False)
            time.sleep(0.005)

    from desktop_conversation import picture

    with dc.Session("second", lambda *_: None) as reader:
        chosen = reader.models()[0]["model"]
    win = Shell(None)
    pane = win.chat
    pane.cwd = tmp
    pane.model = chosen
    pane.pictures = [("sample", picture("workbench/brand.png"))] * 2
    pane.draw_pictures()
    pane.editor.get_buffer().set_text("test attachments")
    pane.send.clicked()
    pump(lambda: not pane.session)
    assert not pane.pictures and Reply.last["model"] == chosen, pane.note.get_text()
    assert json.dumps(Reply.last).count("input_image") == 2
    pane.new()
    pane = win.chat
    assert win.stack.get_visible_child_name() == "chat"
    assert pane.name == "second"
    pane.cwd = tmp
    pane.editor.get_buffer().set_text("desktop-gamma")
    pane.send.clicked()
    pump(lambda: not pane.session)
    assert pane.messages[-1] == ("assistant", "mock-reply"), pane.note.get_text()
    pane.reuse("edit")
    assert pane.draft() == "desktop-gamma"
    pane.reuse("quote")
    quoted = "【引用 · AI 回复，仅作上下文】\n> mock-reply\n\n【本次消息】\ndesktop-gamma"
    assert pane.draft() == quoted
    pane.reuse("edit")
    assert pane.draft() == quoted
    pane.jump_latest()
    assert pane.follow and not pane.session
    ident = pane.tid
    assert ident
    print("listed", len(api.chats()))
    pane.editor.get_buffer().set_text("desktop-delta")
    win.loaded(
        [dict(name=n, state="已登录", error="", windows=[]) for n in ("first", "second")], True
    )
    pane.flush_draft()
    assert pane.draft_path().read_text() == "desktop-delta"
    assert pane.draft_path().stat().st_mode & 0o077 == 0
    pane.new()
    assert not pane.draft()
    pane.drafts.clear()
    pane.open((ident, "合成对话", tmp, 0))
    pump(lambda: not pane.session)
    assert pane.draft() == "desktop-delta"
    pane.account.clicked()
    assert win.in_accounts()
    win.dispatch("select", "first")
    assert win.in_accounts()
    win.dispatch("chat", "")
    assert pane.name == "first" and dc.selected() == "first"
    assert pane.tid == ident and pane.draft() == "desktop-delta"
    pane.send.clicked()
    pump(lambda: not pane.session)
    assert pane.tid == ident and len(pane.messages) == 4, pane.note.get_text()
    assert not pane.draft_path().exists()
    dc.select("second")
    pane.new()
    pane.open((ident, "合成对话", tmp, 0))
    pump(lambda: not pane.session)
    assert [t[1] for t in pane.messages] == [
        "desktop-gamma",
        "mock-reply",
        "desktop-delta",
        "mock-reply",
    ], pane.note.get_text()
    assert pane.valid and pane.name == "second"
    dc.select("first")
    pane.base = "outdated"
    pane.editor.get_buffer().set_text("do not send")
    pane.send.clicked()
    pump(lambda: not pane.session)
    assert pane.draft() == "do not send" and "新消息" in pane.note.get_text()
    print("PASS: GTK chat, selected profile, same thread, history, stale guard")
    pane.new()
    pane.cwd = tmp
    pane.editor.get_buffer().set_text("stop-this-turn")
    hold.set()
    pane.send.clicked()
    pump(lambda: received.is_set() and bool(pane.base))
    assert pane.fork.get_visible()
    branch = pane.spawn_branch("BRANCH_TEST", "partial-test")
    pump(lambda: not branch.session)
    assert branch.tid != pane.tid and branch.valid, branch.note.get_text()
    assert (
        branch.messages[-1] == ("assistant", "mock-reply")
        and pane.session
        and not pane.session.stop.is_set()
    )
    assert "partial-test" in branch.messages[-2][1]
    branch.get_toplevel().destroy()
    assert not win.branches
    print("PASS concurrent GTK branch")

    win.navigate("accounts")
    win.dispatch("select", "second")
    assert win.in_accounts()
    win.dispatch("chat", "")
    assert pane.active_name == "first" and pane.name == "second"
    pane.send.clicked()
    pump(lambda: not pane.session)
    hold.clear()
    print("interrupt", pane.note.get_text())
    assert "已停止" in pane.note.get_text()
    pane.new()
    pane.cwd = tmp
    with patch.object(a, "proxied", side_effect=ValueError()):
        pane.editor.get_buffer().set_text("keep draft")
        pane.send.clicked()
        pump(lambda: not pane.session)
        assert (
            not pane.tid and pane.draft() == "keep draft" and "代理检查失败" in pane.note.get_text()
        )
    win.destroy()
    end = time.monotonic() + 0.4
    pump(lambda: time.monotonic() > end)
    print("PASS: active account pinned, interrupt and failed proxy")
