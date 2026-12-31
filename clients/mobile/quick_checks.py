"""Run in the quick-start builder, including on Windows and macOS."""

import asyncio
import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import ExitStack
from unittest.mock import patch

from quick import Owner, DesktopHandler, certificate, create
from easy_providers import ProtocolError, DashAgent, dash, install


class Quick(unittest.TestCase):
    def test_home(self):
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
            server = stack.enter_context(create(0, {}, handler=DesktopHandler))
            try:
                owner = Owner(server, stack, Path(tmp), tmp)
                ticket = owner.once.encode()
                token = owner.manage(ticket, dict(op="enter"))["owner"].encode()
                self.assertNotEqual(server.auth[7:], token)
                for bad in (ticket, server.auth[7:], b""):
                    with self.assertRaises(PermissionError):
                        owner.manage(bad, dict(op="status"))
                self.assertIsNone(owner.ticket)
                self.assertFalse(owner.manage(token, dict(op="status"))["community"])
                owner.prepare("demo", "")
                before = server.desk.state["version"]
                with patch("quick.dash"):
                    owner.prepare("dash", "test-only")
                self.assertEqual(list(server.agents), ["demo", "dash"])
                self.assertGreater(server.desk.state["version"], before)
                self.assertEqual(server.desk.default, "dash")
                self.assertIn("千问", str(server.desk.render(server, "tavi")))
                self.assertFalse(server.desk.island)
                self.assertNotIn("test-only", str(owner.manage(token, dict(op="status"))))
                self.assertEqual(len(certificate(["127.0.0.1"])[1]), 64)
            finally:
                server.loop.call_soon_threadsafe(server.loop.stop)
                server.worker.join()
                server.loop.close()

    def test_provider(self):
        calls = []

        def respond(request, timeout):
            calls.append(request)
            payload = (
                {"data": [{"id": "qwen-plus"}]}
                if request.data is None
                else {"choices": [{"message": {"content": "reply"}}]}
            )
            return io.BytesIO(json.dumps(payload).encode())

        with patch("easy_providers.fetch", side_effect=respond):
            dash("test-only")
            self.assertIsNone(calls[0].data)
            a = DashAgent("test-only", ".")
            for i in range(9):
                self.assertEqual(asyncio.run(a.ask(str(i))), "reply")
            self.assertEqual(len(json.loads(calls[-1].data)["messages"]), 13)
            self.assertFalse(a.fresh().events)
            self.assertNotIn(b"test-only", calls[-1].data)
            asyncio.run(a.close())
            self.assertFalse(a.events)

    def test_download_integrity(self):
        with tempfile.TemporaryDirectory() as d, patch(
            "easy_providers.fetch", return_value=io.BytesIO(b"broken")
        ):
            with self.assertRaisesRegex(ProtocolError, "完整性"):
                install(Path(d), lambda *_: None)
            self.assertEqual(list(Path(d).iterdir()), [])
