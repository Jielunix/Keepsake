import json
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from keepsake import history, model, scanner
from keepsake.collection import database, forget_source, gallery, turn


MONDAY = datetime(2026, 12, 21, 21).timestamp()
FIRST = "I’m on the last page of my first novel in Spanish."
QUESTION = "Did you finish the book?"
ANSWER = "Yes, just now!"
BOOK = dict(record=2, context=[0, 1], quote=ANSWER, summary="You finished your first novel in Spanish.",
            purposes=["milestone"])


class DailyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        env = patch.dict(os.environ, KEEPSAKE_HOME=folder.name, HERMES_HOME=folder.name, CODEX_HOME=folder.name)
        env.start()
        self.addCleanup(env.stop)
        clock = patch("time.time", return_value=MONDAY)
        self.now = clock.start()
        self.addCleanup(clock.stop)
        request = patch("keepsake.model.request_findings", return_value=([], "Unverified", 0))
        self.model = request.start()
        self.addCleanup(request.stop)
        self.source = sqlite3.connect(self.home/"state.db")
        self.addCleanup(self.source.close)
        self.source.executescript("""
            CREATE TABLE sessions(id TEXT,source TEXT);
            CREATE TABLE messages(id INTEGER PRIMARY KEY,session_id TEXT,role TEXT,content TEXT,timestamp REAL);
            INSERT INTO sessions VALUES ('a','cli'),('remote','telegram');
        """)
        self.add("user", FIRST)
        self.add("assistant", QUESTION)
        self.configure()

    def configure(self):
        return gallery(dict(action="sources", sources=["conversation"], history=["hermes-conversation"],
                            background=True, dailyReview=True, model="small", endpoint=model.endpoint()), "hermes")

    def add(self, role, text, session="a"):
        with self.source:
            self.source.execute("INSERT INTO messages VALUES(NULL,?,?,?,?)",
                                (session,role,text,self.now.return_value))

    def review(self, *findings):
        self.model.return_value = (list(findings), "Verified", 14)
        self.assertTrue(scanner.scan_once("hermes"))
        return gallery({}, "hermes")["history"][0]

    def saved(self):
        return gallery(dict(action="observations"), "hermes")

    def evidence(self):
        return gallery(dict(action="evidence", id=1), "hermes")

    def test_daily_story_and_explicit_rescan(self):
        self.review()
        self.assertEqual(self.saved(), [])
        self.now.return_value += 4*3600
        self.add("user", ANSWER)
        self.assertFalse(scanner.scan_once("hermes"))
        self.now.return_value = MONDAY + 86400
        state = self.review(BOOK)
        self.assertEqual(state["tokens"], 28)
        self.assertEqual(self.model.call_args.args[:2], ("small",model.endpoint()))
        records = self.model.call_args.args[-1]["records"]
        self.assertEqual([r["text"] for r in records], [FIRST, QUESTION, ANSWER])
        self.assertEqual([r["eligible"] for r in records], [False,False,True])
        self.assertEqual(self.saved()[0]["reported"], "2026-12-22")
        self.assertEqual([t["role"] for t in self.evidence()["turns"]], ["user","assistant","user"])
        self.assertNotIn(BOOK["summary"], json.dumps(gallery({}, "hermes")))
        with database("hermes") as db:
            self.assertNotIn(QUESTION, str(list(db.iterdump())))
        self.now.return_value += 86400
        self.add("user", "Where should we eat?")
        self.review()
        self.now.return_value += 86400
        self.review()
        self.assertEqual(self.model.call_count, 3)
        gallery(dict(action="rescan"), "hermes")
        self.review(BOOK)
        self.assertEqual(self.model.call_count, 4)
        self.assertEqual(len(self.saved()), 1)
        state = gallery({}, "hermes")
        self.assertFalse(state["goals"] or state["items"] or state["pending"] or state["notice"])

    def test_changed_question_and_missed_days(self):
        self.add("user", ANSWER)
        self.review(BOOK)
        with self.source:
            self.source.execute("UPDATE messages SET content='Did you take a break?' WHERE id=2")
        self.assertIn("changed", self.evidence()["error"])
        self.now.return_value += 4*86400
        self.review()
        records = self.model.call_args.args[-1]["records"]
        self.assertEqual(records[1]["text"], "Did you take a break?")
        self.assertTrue(records[2]["eligible"])
        self.assertTrue(self.saved()[0]["disputed"])
        self.assertFalse(scanner.scan_once("hermes"))

    def test_private_filtered_and_oversized_threads(self):
        self.add("user", "Secret from gateway", "remote")
        self.add("tool", "secret")
        self.add("user", "This is private")
        self.add("assistant", "Echo")
        with self.source:
            self.source.execute("INSERT INTO sessions VALUES ('big','cli')")
        self.add("user", "x"*12001, "big")
        self.assertIn("too long", self.review()["status"])
        self.assertEqual([t["text"] for t in self.model.call_args.args[-1]["records"]], [FIRST,QUESTION])
        self.assertEqual(self.model.call_count, 1)

    def test_revoke_and_reenable_during_request(self):
        self.add("user", ANSWER)
        def revoke(*args):
            self.assertFalse(scanner.scan_once("hermes"))
            self.assertEqual(turn(ANSWER, "hermes"), "")
            gallery(dict(action="sources", sources=[]), "hermes")
            self.configure()
            return [BOOK], "Verified", 7
        self.model.side_effect = revoke
        self.review()
        self.assertFalse(self.saved())
        self.model.side_effect = None
        self.review(BOOK)
        with patch.dict(os.environ, HERMES_HOME=str(self.home/"another")):
            self.assertFalse(self.saved())
            self.assertIn("error", self.evidence())
        gallery(dict(action="sources",sources=[]), "hermes")
        with patch("keepsake.history.conversations") as read:
            self.assertIn("error", self.evidence())
            self.assertFalse(self.saved())
            self.assertFalse(scanner.scan_once("hermes"))
            read.assert_not_called()

    def test_unavailable_and_changed_during_request(self):
        self.add("user", ANSWER)
        def edit(*args):
            self.add("user", "Another turn")
            return [BOOK], "Verified", 1
        self.model.side_effect = edit
        self.assertIn("Source changed", self.review()["status"])
        self.assertFalse(self.saved())
        self.model.side_effect = None
        self.now.return_value += 31
        self.review(BOOK)
        (self.home/"state.db").rename(self.home/"moved.db")
        self.assertIn("unavailable", self.evidence()["error"])
        self.now.return_value += 86400
        self.assertIn("Unavailable", self.review()["status"])

    def test_invalid_findings_and_retry(self):
        self.add("user", ANSWER)
        for change in (dict(record=1,context=[],quote=QUESTION),dict(quote="invented"),dict(context=[99]),
                       dict(purposes=["award"]),dict(record=True),dict(summary="")):
            self.assertIn("failed",self.review(dict(BOOK,**change))["status"])
            self.assertFalse(self.saved())
            self.now.return_value += 86400
        self.review(BOOK)
        self.add("user", "What time is it?")
        self.now.return_value += 86400
        self.assertIn("failed",self.review(BOOK)["status"])
        self.assertEqual(len(self.saved()),1)

    def test_failed_commit_rolls_back_then_restarts(self):
        self.add("user", ANSWER)
        with database("hermes") as db:
            db.execute("""CREATE TRIGGER fail BEFORE INSERT ON conversation_reviews
                        BEGIN SELECT RAISE(ABORT,'interrupted'); END""")
        self.assertIn("pending",self.review(BOOK)["status"])
        self.assertFalse(self.saved())
        with database("hermes") as db:
            db.execute("DROP TRIGGER fail")
        self.now.return_value += 31
        self.review(BOOK)
        self.assertEqual(len(self.saved()),1)
        with database("hermes") as db:
            forget_source(db, history.digest("a"), erase=True)
        self.assertFalse(self.saved())
        gallery(dict(action="rescan"), "hermes")
        self.review()
        self.assertEqual(self.model.call_count, 2)

    def test_model_failure_and_mismatch(self):
        self.model.side_effect = ValueError("Unavailable")
        self.assertIn("pending",self.review()["status"])
        self.now.return_value += 31
        self.model.side_effect = ValueError("Model mismatch")
        self.assertEqual(self.review()["verification"], "Mismatch")
        self.assertFalse(scanner.scan_once("hermes"))
        self.assertFalse(self.saved())

    def test_desktop_and_unsupported_log(self):
        prefs = dict(action="sources", sources=["conversation"], background=True,
                     dailyReview=True, model="small", endpoint=model.endpoint())
        with self.assertRaises(ValueError):
            gallery(dict(prefs,history=["codex-conversation"]))
        gallery(dict(prefs,history=["codex-desktop"]))
        catalog = sqlite3.connect(self.home/"state_5.sqlite")
        catalog.executescript("""CREATE TABLE threads(id,source,thread_source,archived,memory_mode,attached_thread_parent_id);
            INSERT INTO threads VALUES ('a','vscode','user',0,'enabled',NULL),('b','vscode','user',1,'enabled',NULL);""")
        catalog.close()
        db = sqlite3.connect(self.home/history.DESKTOP)
        db.execute("CREATE TABLE thread_items(thread_id,item_type,item_json,created_at_ms)")
        for thread, role, text in [('b','userMessage','archived'),('a','userMessage',FIRST),
                                   ('a','agentMessage',QUESTION),('a','userMessage',ANSWER)]:
            item = dict(type=role, text=text) if role=="agentMessage" else dict(type=role,content=[dict(type="text",text=text)])
            db.execute("INSERT INTO thread_items VALUES(?,?,?,?)",(thread,role,json.dumps(item),MONDAY*1000))
        db.commit()
        db.close()
        self.model.return_value = ([BOOK],"Verified",1)
        self.assertTrue(scanner.scan_once("codex"))
        self.assertEqual([t["text"] for t in gallery(dict(action="evidence", id=1))["turns"]],[FIRST,QUESTION,ANSWER])
        self.assertFalse(self.saved())

    def test_upgrade_pauses_old_grants_until_explicit_approval(self):
        with database("hermes") as db:
            db.execute("ALTER TABLE scans DROP COLUMN daily")
            db.execute("DROP TABLE observations")
            db.execute("DROP TABLE conversation_reviews")
            db.execute("INSERT INTO live VALUES ('hash','unused','a',?,0)",(MONDAY+180,))
            db.execute("INSERT INTO aliases VALUES ('blocked',NULL)")
            db.execute("PRAGMA user_version=6")
        self.assertFalse(scanner.scan_once("hermes"))
        self.assertFalse(gallery({}, "hermes")["history"])
        self.model.assert_not_called()
        with database("hermes") as db:
            self.assertFalse(db.execute("SELECT * FROM live").fetchall())
            self.assertEqual(db.execute("SELECT key FROM aliases").fetchone()[0],"blocked")
        self.configure()
        self.review()
        self.model.assert_called_once()

    def test_wrong_meaning_is_visible_in_the_evidence(self):
        self.add("user", ANSWER)
        with self.source:
            self.source.execute("UPDATE messages SET content='Did you take a break?' WHERE id=2")
        self.review(BOOK)
        self.assertEqual(self.saved()[0]["summary"], BOOK["summary"])
        self.assertEqual(self.evidence()["turns"][1]["text"], "Did you take a break?")

    def test_repeat_settings_save_does_not_advance_schedule(self):
        self.review()
        self.add("user", ANSWER)
        self.configure()
        self.assertFalse(scanner.scan_once("hermes"))
        self.now.return_value += 86400
        self.review(BOOK)
        self.assertEqual(len(self.saved()),1)

    def test_edit_does_not_allow_unrelated_old_evidence(self):
        self.add("user", ANSWER)
        self.add("user", "I moved house today.")
        self.review()
        with self.source:
            self.source.execute("UPDATE messages SET content='Did you finish it?' WHERE id=2")
        self.now.return_value += 86400
        unrelated = dict(record=3, context=[], quote="I moved house today.",
                         purposes=["life_change"], summary="You moved house.")
        self.assertIn("failed", self.review(unrelated)["status"])
        self.assertFalse(self.saved())
        self.now.return_value += 31
        self.review(BOOK)
        self.assertEqual(self.saved()[0]["summary"], BOOK["summary"])
