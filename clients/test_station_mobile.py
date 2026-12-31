"""No provider, credentials, or network required."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from mobile.qwen import StationQwen, ProtocolError, QwenAgent
from station_tools import Tools


class StationMobile(unittest.IsolatedAsyncioTestCase):
    async def test_scoped_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tools = Tools(root)
            work = root / "project"
            work.mkdir()
            with self.assertRaises(ValueError):
                StationQwen(tools, work)
            with patch.object(tools, "installed", return_value=True), patch.object(
                tools, "provider"
            ):
                tools.configure("https://example.invalid/v1", "fixture", "model-a")
                with self.assertRaises(ValueError):
                    StationQwen(tools, root)
                with patch.object(QwenAgent, "__init__", return_value=None):
                    agent = StationQwen(tools, work)
                profile = tools.root / tools.read()["id"] / "mobile" / "profile"
                self.assertTrue(profile.is_dir())
                self.assertNotIn("fixture", (profile / ".qwen/settings.json").read_text())
                self.assertEqual(agent.environment()["OPENAI_MODEL"], "model-a")
                agent.close = AsyncMock()
                with patch.object(QwenAgent, "ask", new_callable=AsyncMock) as send:
                    await agent.ask("one")
                    tools.toggle(False)
                    with self.assertRaises(ProtocolError):
                        await agent.ask("two")
                    tools.configure("https://example.invalid/v1", "replacement", "model-b")
                    with self.assertRaises(ProtocolError):
                        await agent.ask("three")
                    send.assert_awaited_once()
                    self.assertEqual(agent.close.await_count, 2)
