import json
import os
import re
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from keepsake.collection import database, dispatch, gallery, turn
from keepsake.history import LIMIT

NOW = datetime(2026, 3, 5, 12).timestamp()
FINDING = dict(record=0, title="The last page", theme="Learning", motif="book",
               story="You finished your first novel in Spanish.", event="first Spanish novel",
               significance="Reading independently was a long-standing goal.")
PLAN = dict(source="conversation", action="plan", title="Out on the water",
            condition="Learn to sail a dinghy")


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        (self.home / "memories").mkdir()
        env = patch.dict(os.environ, KEEPSAKE_HOME=tmp.name, CODEX_HOME=tmp.name, HERMES_HOME=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        clock = patch("keepsake.collection.time.time", return_value=NOW)
        self.now = clock.start()
        self.addCleanup(clock.stop)
        self.log = self.home / "history.jsonl"
        self.configure()

    def configure(self, *options):
        return gallery(dict(action="sources", sources=["conversation","memory"], history=list(options)))

    def append(self, *texts):
        with self.log.open("a") as log:
            for text in texts:
                print(json.dumps({"ts": NOW, "text": text}), file=log)

    def ticket(self, agent="codex"):
        hint = turn("Hello", agent)
        self.assertNotIn("Spanish novel", hint)
        return re.search(r"ticket (\w+) only", hint)[1]

    def review(self, ticket, agent="codex", **kwargs):
        return dispatch(agent, "review_keepsake", dict(ticket=ticket, **kwargs))

    def test_incremental_history_with_original_day_and_replays(self):
        self.append("I read my first Spanish novel on May 1, 2023.", *map(str, range(LIMIT)))
        self.assertNotIn("ticket", turn())
        self.configure("codex-conversation")
        self.assertEqual(turn("urgent"), "")
        ticket = self.ticket()
        self.assertNotIn("ticket", turn())
        batch = json.loads(self.review(ticket))
        self.assertEqual(len(batch["records"]), LIMIT)
        self.review(ticket, findings=[dict(FINDING, day="2023-05-01")])
        state = gallery({})
        self.assertEqual(state["items"][0]["day"], "2023-05-01")
        self.assertTrue(state["items"][0]["fresh"])
        self.assertEqual(state["pending"], 0)
        self.assertEqual(state["ready"], ["2023-05", "2023"])
        with self.assertRaises(ValueError):
            self.review(ticket)
        ticket = self.ticket()
        self.assertEqual(len(json.loads(self.review(ticket))["records"]), 1)
        self.review(ticket, findings=[])
        self.assertNotIn("ticket", turn())
        self.append("Another memory")
        self.now.return_value += 86401
        ticket = self.ticket()
        records = json.loads(self.review(ticket))["records"]
        self.assertEqual([r["text"] for r in records], ["Another memory"])
        self.review(ticket, findings=[])
        with database() as db:
            self.assertNotIn("Another memory", str(list(db.iterdump())))

    def test_desktop_history_is_separate_and_user_text_only(self):
        state = sqlite3.connect(self.home / "state_5.sqlite")
        state.executescript("""
            CREATE TABLE threads (id, source, thread_source, archived, memory_mode, attached_thread_parent_id);
            INSERT INTO threads VALUES ('ok','vscode','user',0,'enabled',NULL),
                ('old','vscode',NULL,0,'enabled',NULL), ('child','vscode','user',0,'enabled','ok'),
                ('off','vscode','user',0,'disabled',NULL), ('archive','vscode','user',1,'enabled',NULL),
                ('agent','vscode','agent_created_thread',0,'enabled',NULL), ('cli','cli','user',0,'enabled',NULL);
        """)
        state.close()
        db = sqlite3.connect(self.home / "thread_history_1.sqlite")
        db.execute("CREATE TABLE thread_items(thread_id, item_type, item_json, created_at_ms)")
        def add(thread, text, kind="userMessage"):
            payload = {"type":kind, "content":[{"type":"text","text":text},{"type":"image","url":"secret"}]}
            db.execute("INSERT INTO thread_items VALUES (?,?,?,?)", (thread, kind, json.dumps(payload), NOW*1000))
        for thread in ("child", "off", "archive", "agent", "cli"):
            add(thread, "excluded")
        add("ok", "assistant", "agentMessage")
        add("ok", "api_key: private")
        add("old", "First novel")
        add("ok", "Second novel")
        db.commit()
        db.close()
        self.configure("codex-conversation")
        self.assertNotIn("ticket", turn("Hello"))
        self.configure("codex-desktop")
        ticket = self.ticket()
        batch = json.loads(self.review(ticket))
        self.assertEqual([r["text"] for r in batch["records"]], ["First novel", "Second novel"])
        self.assertEqual(batch["records"][0]["reported"], "2026-03-05")
        self.review(ticket, findings=[])
        self.assertEqual(gallery({})["history"][0]["option"], "codex-desktop")
        self.now.return_value += 86401
        self.assertNotIn("ticket", turn("Hello"))
        with self.assertRaises(ValueError):
            gallery(dict(action="sources", sources=["memory"], history=["codex-desktop"]))

    def test_edit_memory_skips_unchanged_and_private_lines(self):
        notes = self.home / "memories/MEMORY.md"
        notes.write_text("old memory\npassword: never\nold memory\n")
        self.configure("codex-memory")
        ticket = self.ticket()
        self.assertEqual(len(json.loads(self.review(ticket))["records"]), 1)
        self.review(ticket, findings=[])
        notes.write_text("different\nold memory\n")
        self.now.return_value += 86401
        ticket = self.ticket()
        records = json.loads(self.review(ticket))["records"]
        self.assertEqual([r["text"] for r in records], ["different"])
        self.review(ticket, findings=[FINDING])
        self.assertEqual(gallery({})["items"][0]["source"], "memory")

    def test_batch_is_atomic_scoped_and_revocable(self):
        self.append("First Spanish novel", "Other")
        self.configure("codex-conversation")
        ticket = self.ticket()
        with self.assertRaises(ValueError):
            self.review(ticket, "hermes")
        with self.assertRaises(ValueError):
            self.review(ticket, findings=[])
        self.review(ticket)
        with self.assertRaises(ValueError):
            self.review(ticket, findings=[FINDING, dict(FINDING, record=1, day="2026-03-06")])
        self.assertFalse(gallery({})["items"])
        self.assertEqual(gallery({})["pending"], 0)
        self.configure()
        with self.assertRaises(ValueError):
            self.review(ticket, findings=[])
        self.configure("codex-conversation")
        retry = self.ticket()
        self.assertNotEqual(ticket, retry)
        self.now.return_value += 601
        with self.assertRaises(ValueError):
            self.review(retry)
        self.assertEqual(len(json.loads(self.review(self.ticket()))["records"]), 2)

    def test_hermes_cli_only_and_report_date_fallback(self):
        db = sqlite3.connect(self.home / "state.db")
        db.executescript("""
            CREATE TABLE sessions (id TEXT,source TEXT);
            CREATE TABLE messages (id INTEGER,session_id TEXT,role TEXT,content TEXT,timestamp REAL);
            INSERT INTO sessions VALUES ('1','cli'),('2','telegram');
            INSERT INTO messages VALUES (1,'1','assistant','assistant reply',1),
                (2,'2','user','gateway',1),(3,'1','user','Spanish novel',1);
        """)
        db.close()
        self.configure("hermes-conversation")
        self.assertNotIn("ticket", turn("Hello", "codex"))
        ticket = self.ticket("hermes")
        records = json.loads(self.review(ticket, "hermes"))["records"]
        self.assertEqual([r["text"] for r in records], ["Spanish novel"])
        self.review(ticket, "hermes", findings=[FINDING])
        self.assertEqual(gallery({})["items"][0]["day"], datetime.fromtimestamp(1).date().isoformat())

    def test_hidden_revision_and_evidence_based_completion(self):
        dispatch("codex", "shape_goal", PLAN)
        dispatch("codex", "shape_goal", PLAN)
        state = gallery({})
        self.assertEqual(state["items"], [])
        self.assertEqual(state["ready"], [])
        goal, = state["goals"]
        for field in ["title", "condition"]:
            self.assertNotIn(PLAN[field], json.dumps(state))
        self.assertIn(PLAN["condition"], turn("Hello"))
        dispatch("codex", "shape_goal", dict(PLAN, action="revise", id=goal["id"], hidden=False,
                                               title="The last page", condition="Read a novel in Spanish"))
        self.assertNotIn("The last page", json.dumps(gallery({})))
        evidence = dict(FINDING, source="conversation", goal_id=goal["id"], title="Fresh eyes")
        del evidence["record"]
        with self.assertRaises(ValueError):
            dispatch("codex", "keep_moment", dict(evidence, day="2024-03-01"))
        self.assertEqual(len(gallery({})["goals"]), 1)
        dispatch("codex", "keep_moment", evidence)
        self.assertFalse(gallery({})["goals"])
        self.assertEqual(gallery({})["pending"], 1)
        self.now.return_value += 86400
        self.assertEqual(gallery({})["items"][0]["title"], "The last page")

    def test_retire_without_penalty_or_replay(self):
        for manual in (True, False):
            dispatch("hermes", "shape_goal", dict(PLAN, hidden=False))
            goal, = gallery({})["goals"]
            self.assertEqual(goal["title"], PLAN["title"])
            if manual:
                gallery(dict(action="retire", id=goal["id"]))
            else:
                dispatch("hermes", "shape_goal", dict(action="retire", id=goal["id"], source="conversation"))
            state = gallery({})
            self.assertEqual((state["goals"],state["items"],state["notice"]), ([], [], ""))


if __name__ == "__main__":
    unittest.main()
