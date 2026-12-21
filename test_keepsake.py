import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch, Mock

from keepsake import register
from keepsake.collection import database, gallery, save, turn

EVENT = dict(source="conversation", title="Out of the garage", motif="record", theme="Music",
             event="first street concert", story="You played your first street concert.")
DEC = datetime(2025, 12, 27, 12).timestamp()
JAN = datetime(2026, 1, 1, 1).timestamp()


class CollectionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, KEEPSAKE_HOME=folder.name)
        env.start()
        self.addCleanup(env.stop)
        clock = patch("keepsake.collection.time.time", return_value=DEC)
        self.now = clock.start()
        self.addCleanup(clock.stop)

    def submit(self, **kwargs):
        with database() as db:
            save(db, {**EVENT, **kwargs}, DEC)

    def allow(self):
        gallery({"action": "sources", "sources": ["conversation"]})

    def test_opt_in_validation_and_purge(self):
        self.assertEqual(turn(), "")
        with self.assertRaises(ValueError):
            self.submit()
        self.allow()
        for invalid in ({"source": "memory"}, {"source": "project"}, {"day": "2026-01-01"},
                        {"event": "..."}, {"title": " "}, {"motif": "whatever"},
                        {"story": "a" * 421}, {"raw_prompt": "private"}):
            with self.assertRaises(ValueError):
                self.submit(**invalid)
        self.submit()
        self.assertEqual(gallery({"action": "sources", "sources": []})["pending"], 1)
        self.assertEqual(gallery({"action": "clear"})["pending"], 0)
        self.assertEqual(turn(), "")

    def test_delay_dedup_and_rollover(self):
        self.allow()
        self.submit()
        self.submit(event="First STREET concert!", title="Another title")
        before = gallery({})
        self.assertEqual(before["pending"], 1)
        self.assertNotIn(EVENT["title"], json.dumps(before))
        self.now.return_value = DEC + 6 * 3600 - 1
        self.assertEqual(gallery({})["items"], [])
        self.now.return_value = DEC + 24 * 3600
        notice = turn()
        self.assertIn("1 new achievement", notice)
        self.assertNotIn(EVENT["title"], notice)
        self.assertNotIn("unlocked", turn())
        self.assertEqual(gallery({})["ready"], [])
        self.now.return_value = JAN
        self.assertIn("2 new replays", turn())
        self.assertNotIn("new replay", turn())
        self.assertEqual(gallery({})["ready"], ["2025-12", "2025"])

    def test_late_unlock_management_and_replay_erasure(self):
        self.allow()
        self.submit()
        self.now.return_value = JAN
        state = gallery({})
        self.assertIn("2 new replays", state["notice"])
        self.assertEqual(gallery({})["notice"], "")
        key = state["items"][0]["id"]
        self.assertTrue(gallery(dict(action="favorite", id=key))["items"][0]["favorite"])
        edited = gallery(dict(action="edit", id=key, title="Busking", story="A concert.", theme="Music"))
        self.assertEqual(edited["items"][0]["title"], "Busking")
        deleted = gallery(dict(action="delete", id=key))
        self.assertEqual(deleted["ready"], [])
        self.assertEqual(deleted["items"], [])

    def test_hermes_hook_and_tool(self):
        context = Mock()
        register(context)
        hook = context.register_hook.call_args.args[1]
        submit = context.register_tool.call_args.kwargs["handler"]
        self.assertIn("error", json.loads(submit(EVENT)))
        self.allow()
        self.assertIsNone(hook(platform="telegram"))
        self.assertIsNone(hook(platform="cli", parent_session_id="child"))
        self.assertIn("keep_moment", hook(platform="cli"))
        self.assertIn("result", json.loads(submit(EVENT)))
        self.assertEqual(gallery({})["pending"], 1)

    def test_codex_hook_and_mcp(self):
        self.allow()
        def run(args, *messages):
            data = "".join(json.dumps(m) + "\n" for m in messages)
            out = subprocess.check_output([sys.executable, "keepsake/bridge.py", *args], text=True, input=data)
            return [json.loads(line) for line in out.splitlines()]
        hook, = run(["hook"], {"hook_event_name": "UserPromptSubmit", "prompt": "private text"})
        context = hook["hookSpecificOutput"]["additionalContext"]
        self.assertIn("keep_moment", context)
        self.assertNotIn("private text", context)
        def request(i, method, **params):
            return dict(jsonrpc="2.0", id=i, method=method, params=params)
        init, tools, error, ok = run([], request(1, "initialize", protocolVersion="2025-06-18"),
            {"jsonrpc": "2.0", "method": "notifications/initialized"}, request(2, "tools/list"),
            request(3, "tools/call", name="keep_moment", arguments={}),
            request(4, "tools/call", name="keep_moment", arguments=EVENT))
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(tools["result"]["tools"][0]["name"], "keep_moment")
        self.assertTrue(error["result"]["isError"])
        self.assertFalse(ok["result"]["isError"])
        self.assertEqual(gallery({})["pending"], 1)


if __name__ == "__main__":
    unittest.main()
