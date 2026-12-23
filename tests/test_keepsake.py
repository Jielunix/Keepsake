import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch, Mock

from keepsake import register, history
from keepsake.__main__ import adopt
from keepsake.collection import database, gallery, save, turn

EVENT = dict(source="conversation", title="Out of the garage", motif="record", theme="Music",
             event="first street concert", significance="First performance after only playing alone.",
             story="You played your first street concert.")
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

    def test_welcome_is_per_profile_and_skip_never_enables_discovery(self):
        self.assertTrue(gallery({})["welcome"])
        with self.assertRaises(ValueError):
            gallery(dict(action="sources", sources=["conversation"], history=["codex-desktop"]))
        self.assertTrue(gallery({})["welcome"])
        gallery(dict(action="skipWelcome"))
        state = gallery({})
        self.assertFalse(state["welcome"])
        self.assertEqual((state["sources"], state["history"]), ([], []))
        self.assertTrue(gallery({}, "hermes")["welcome"])
        gallery(dict(action="sources", sources=["memory"]), "hermes")
        self.assertFalse(gallery({}, "hermes")["welcome"])

    def test_upgrade_preserves_saved_cards_and_preferences(self):
        path = os.path.join(os.environ["KEEPSAKE_HOME"], "collection.sqlite3")
        old = sqlite3.connect(path)
        old.executescript("""
            CREATE TABLE settings (source TEXT PRIMARY KEY);
            INSERT INTO settings VALUES ('memory');
            CREATE TABLE moments (id INTEGER PRIMARY KEY AUTOINCREMENT, fingerprint TEXT UNIQUE,
                source TEXT, day TEXT, title TEXT, story TEXT, theme TEXT, motif TEXT,
                due INTEGER, favorite INTEGER DEFAULT 0, notified INTEGER DEFAULT 0);
            INSERT INTO moments VALUES (1, 'old', 'memory', '2025-12-01', 'First show',
                'You played.', 'Music', 'record', 0, 1, 1);
            CREATE TABLE replays (period TEXT PRIMARY KEY, notified INTEGER DEFAULT 0);
        """)
        old.execute("CREATE TABLE history (agent TEXT, file TEXT, profile TEXT)")
        old.execute("CREATE TABLE reviewed (agent TEXT, hash TEXT)")
        old.execute("INSERT INTO history VALUES ('codex','history.jsonl',?)", (history.profile("codex"),))
        old.execute("INSERT INTO reviewed VALUES ('codex','saved')")
        old.commit()
        old.close()
        adopt("codex")
        with self.assertRaises(ValueError):
            adopt("codex")
        with database() as db:
            self.assertTrue(db.execute("SELECT 1 FROM reviewed WHERE hash='legacy:saved'").fetchone())
            self.assertFalse(db.execute("SELECT consent FROM discovery").fetchone()[0])
        for _ in range(2):
            state = gallery({})
            card, = state["items"]
            self.assertFalse(state["welcome"])
            self.assertEqual(state["sources"], [])
            self.assertTrue(card["favorite"])
            self.assertFalse(card["fresh"])
            self.assertEqual(card["series"], "")
            self.assertEqual(card["title"], "First show")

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
        notice = turn("Thanks!")
        self.assertIn("1 new achievement", notice)
        self.assertNotIn(EVENT["title"], notice)
        self.assertNotIn("unlocked", turn("Thanks!"))
        self.assertEqual(gallery({})["ready"], [])
        self.now.return_value = JAN
        self.assertIn("2 new replays", turn("All done."))
        self.assertNotIn("new replay", turn("All done."))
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

    def test_rephrasing_enriches_only_pending_stories(self):
        self.allow()
        self.submit()
        extended = EVENT["story"] + " A passerby stopped to listen."
        self.submit(event="street concert first", series="Playing live", story=extended)
        self.assertEqual(gallery({})["pending"], 1)
        self.now.return_value = JAN
        card, = gallery({})["items"]
        self.assertEqual(card["story"], extended)
        self.assertEqual(card["series"], "Playing live")
        self.assertNotIn("significance", card)
        with database() as db:
            save(db, {**EVENT, "story": extended + " Another sentence."}, JAN)
        self.assertEqual(gallery({})["items"][0]["story"], extended)

    def test_series_merge_and_remembered_alias(self):
        self.allow()
        self.submit(series="Playing live")
        self.submit(event="solo show", story="You sold out a solo show.", series="Playing live")
        self.submit(event="street debut", story="You played outside.", day="2025-11-01")
        self.now.return_value = JAN
        second, first, overlap = gallery({})["items"]
        self.assertEqual(first["series"], second["series"])
        gallery(dict(action="favorite", id=overlap["id"]))
        combined = first["story"] + " " + overlap["story"]
        state = gallery(dict(action="merge", id=first["id"], other=overlap["id"], story=combined))
        self.assertNotIn("2025-11", state["ready"])
        self.assertEqual(len(state["items"]), 2)
        self.assertTrue(state["items"][1]["favorite"])
        self.assertEqual(state["items"][1]["story"], combined)
        self.submit(event="street debut", story="A retelling.")
        self.assertEqual(len(gallery({})["items"]), 2)
        gallery(dict(action="delete", id=first["id"]))
        with database() as db:
            self.assertFalse(db.execute("SELECT 1 FROM aliases WHERE moment=?", (first["id"],)).fetchone())

    def test_ready_cards_survive_ignored_alert_and_reveal_one_at_a_time(self):
        self.allow()
        with database() as db:
            for i, due in enumerate((DEC, DEC, JAN)):
                save(db, {**EVENT, "event": f"concert {i}", "story": f"Show {i}"}, due, retrospective=True)
        self.assertIn("2 new achievements unlocked", turn("Thanks!"))
        self.assertEqual(turn("Thanks!"), "")
        for remaining in (2, 1):
            ready = [m for m in gallery({})["items"] if m["fresh"]]
            self.assertEqual(len(ready), remaining)
            gallery(dict(action="seen", id=ready[-1]["id"]))
        state = gallery({})
        self.assertFalse(any(m["fresh"] for m in state["items"]))
        self.assertEqual(state["pending"], 1)
        self.now.return_value = JAN
        self.assertEqual([m["story"] for m in gallery({})["items"] if m["fresh"]], ["Show 2"])

    def test_hidden_cards_cannot_be_merged_or_marked_seen(self):
        self.allow()
        self.submit()
        self.now.return_value = JAN
        with database() as db:
            save(db, {**EVENT, "event": "solo show", "story": "You played a solo show."}, JAN)
        with self.assertRaises(ValueError):
            gallery(dict(action="merge", id=1, other=2, story="Cannot merge"))
        with self.assertRaises(ValueError):
            gallery(dict(action="merge", id=1, other=1, story="Same card"))
        gallery(dict(action="seen", id=2))
        self.now.return_value = JAN + 86400
        self.assertTrue(gallery({})["items"][0]["fresh"])

    def test_focus_cooldown_and_persistent_reveal(self):
        self.allow()
        for reason in ("", "!!", EVENT["story"]):
            with self.assertRaises(ValueError):
                self.submit(significance=reason)
        self.submit()
        self.assertEqual(turn("Hello"), "")
        self.now.return_value = DEC + 4*3600
        self.assertIn("wellbeing", turn("Hello"))
        self.now.return_value = JAN
        self.assertEqual(turn("Urgent incident, please focus"), "")
        self.assertNotIn("unlocked", turn("Thanks, keep going"))
        self.assertIn("unlocked", turn("Thanks!"))
        self.assertEqual(turn("Thanks!"), "")
        state = gallery({})
        self.assertTrue(state["items"][0]["fresh"])
        self.assertEqual(len(state["newReplays"]), 2)
        state = gallery(dict(action="seen", id=state["items"][0]["id"]))
        self.assertFalse(state["items"][0]["fresh"])
        self.assertEqual(gallery(dict(action="seen", period="2025"))["newReplays"], ["2025-12"])

    @patch("keepsake.scanner.start")
    def test_hermes_hook_and_tool(self, start):
        context = Mock()
        register(context)
        hook = context.register_hook.call_args.args[1]
        submit = context.register_tool.call_args_list[0].kwargs["handler"]
        self.assertIn("error", json.loads(submit(EVENT)))
        gallery(dict(action="sources", sources=["conversation"]), "hermes")
        self.assertIsNone(hook(platform="telegram"))
        self.assertEqual(hook(platform="cli", user_message="Urgent outage"), "")
        self.assertIsNone(hook(platform="cli", parent_session_id="child"))
        self.assertIn("keep_moment", hook(platform="cli"))
        self.assertIn("result", json.loads(submit(EVENT)))
        self.assertEqual(gallery({}, "hermes")["pending"], 1)
        self.assertEqual(gallery({})["pending"], 0)

    def test_codex_hook_and_mcp(self):
        self.allow()
        def run(args, *messages):
            data = "".join(json.dumps(m) + "\n" for m in messages)
            out = subprocess.check_output([sys.executable, "keepsake/bridge.py", *args], text=True, input=data)
            return [json.loads(line) for line in out.splitlines()]
        hook, = run(["hook"], {"hook_event_name": "UserPromptSubmit", "prompt": "unrelated text"})
        busy, = run(["hook"], {"hook_event_name": "UserPromptSubmit", "prompt": "Please focus"})
        self.assertEqual(busy["hookSpecificOutput"]["additionalContext"], "")
        context = hook["hookSpecificOutput"]["additionalContext"]
        self.assertIn("keep_moment", context)
        self.assertNotIn("unrelated text", context)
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
