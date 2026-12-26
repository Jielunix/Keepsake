import json
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from keepsake.collection import database, dispatch, gallery, save, turn
from keepsake.history import LIMIT
from keepsake import history, model, scanner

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
        stub = patch("keepsake.model.discover", return_value=([], "Verified", 3))
        self.judge = stub.start()
        self.addCleanup(stub.stop)

    def configure(self, *options, agent="codex", remove=False):
        return gallery(dict(action="sources", sources=["conversation","memory"], history=list(options),
                            model="small", endpoint=model.endpoint(), background=True, removeSources=remove), agent)

    def scan(self, *results, agent="codex"):
        self.judge.return_value = (list(results), "Verified", 3)
        self.assertTrue(scanner.scan_once(agent))
        return gallery({}, agent)

    def records(self):
        return self.judge.call_args.args[2]["records"]

    def append(self, *texts):
        with self.log.open("a") as log:
            for text in texts:
                print(json.dumps({"ts": NOW, "text": text}), file=log)

    def test_scan_status_distinguishes_waiting_empty_completion_and_overdue(self):
        self.configure("codex-conversation")
        self.assertEqual(gallery({"action": "status"})["history"][0]["status"], "Waiting for plugin")
        self.append("A routine question.")
        self.scan()
        status = gallery({"action": "status"})
        self.assertFalse(status["hasCards"])
        self.assertEqual(status["history"][0]["status"], "Caught up")
        self.assertFalse(status["history"][0]["overdue"])
        self.now.return_value += 120
        self.assertTrue(gallery({"action": "status"})["history"][0]["overdue"])

    def test_incremental_history_with_original_day_and_replays(self):
        text = "I read my first Spanish novel on May 1, 2023."
        self.append(text, *map(str, range(LIMIT)))
        self.assertFalse(scanner.scan_once("codex"))
        self.configure("codex-conversation")
        self.assertEqual(turn("urgent"), "")
        self.assertEqual("", turn("Hello"))
        state = self.scan(dict(FINDING, day="2023-05-01", quote=text))
        self.assertEqual(len(self.records()), LIMIT)
        self.assertEqual(state["items"][0]["day"], "2023-05-01")
        self.assertTrue(state["items"][0]["fresh"])
        self.assertEqual(state["pending"], 0)
        self.assertEqual(state["ready"], ["2023-05", "2023"])
        self.scan()
        self.assertEqual(len(self.records()), 1)
        self.assertFalse(scanner.scan_once("codex"))
        self.now.return_value += 31
        self.scan()
        self.assertEqual(self.judge.call_count, 2)
        self.append("I read another Spanish novel")
        self.now.return_value += 31
        self.scan()
        self.scan(dict(FINDING, event="second Spanish novel", quote="I read another Spanish novel",
                       story="You read another Spanish novel."))
        self.assertEqual(gallery({})["pending"], 1)
        with database() as db:
            self.assertNotIn("I read another Spanish novel", str(list(db.iterdump())))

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
        self.assertNotIn("First novel", turn("Hello"))
        self.configure("codex-desktop")
        self.scan()
        self.assertEqual([r["text"] for r in self.records()], ["First novel", "Second novel"])
        self.assertEqual(self.records()[0]["reported"], "2026-03-05")
        self.assertEqual(gallery({})["history"][0]["option"], "codex-desktop")
        with self.assertRaises(ValueError):
            gallery(dict(action="sources", sources=["memory"], history=["codex-desktop"]))
        db = sqlite3.connect(self.home / "thread_history_1.sqlite")
        db.execute("UPDATE thread_items SET item_json=replace(item_json,'First novel','Rewritten') WHERE thread_id='old'")
        db.commit()
        db.close()
        self.now.return_value += 31
        self.scan()
        self.assertEqual([r["text"] for r in self.records()], ["Rewritten"])

    def test_edit_memory_skips_unchanged_and_private_lines(self):
        notes = self.home / "memories/MEMORY.md"
        notes.write_text("old memory\npassword: never\nold memory\n")
        self.configure("codex-memory")
        self.scan()
        self.assertEqual(len(self.records()), 1)
        notes.write_text("I finished my first Spanish novel.\nold memory\n")
        self.now.return_value += 31
        self.scan(dict(FINDING, quote="I finished my first Spanish novel."))
        self.assertEqual(len(self.records()), 1)
        self.assertEqual(gallery({})["pending"], 1)
        self.now.return_value += 86400
        self.assertEqual(gallery({})["items"][0]["source"], "memory")

    def test_batch_is_atomic_scoped_and_revocable(self):
        self.append("I finished a Spanish novel.", "Other")
        self.configure("codex-conversation")
        finding = dict(FINDING, quote="I finished a Spanish novel.")
        self.scan(finding, dict(finding, record=1))
        self.assertFalse(gallery({})["items"])
        self.assertFalse(scanner.scan_once("hermes"))
        self.now.return_value += 31
        def revoke(*args):
            self.configure()
            return [finding], "Verified", 1
        self.judge.side_effect = revoke
        self.scan()
        self.assertFalse(gallery({})["items"])
        self.configure("codex-conversation")
        self.judge.side_effect = None
        self.scan(finding)
        self.assertEqual(len(self.records()), 2)
        self.assertEqual(len(gallery({})["items"]), 1)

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
        self.configure("hermes-conversation", agent="hermes")
        self.assertFalse(scanner.scan_once("codex"))
        state = self.scan(dict(FINDING, quote="Spanish novel"), agent="hermes")
        self.assertEqual([r["text"] for r in self.records()], ["Spanish novel"])
        self.assertEqual(state["items"][0]["day"], datetime.fromtimestamp(1).date().isoformat())

    def test_hidden_revision_and_evidence_based_completion(self):
        dispatch("codex", "shape_goal", PLAN)
        dispatch("codex", "shape_goal", PLAN)
        state = gallery({})
        self.assertEqual(state["items"], [])
        self.assertEqual(state["ready"], [])
        goal, = state["goals"]
        for field in ["title", "condition"]:
            self.assertNotIn(PLAN[field], json.dumps(state))
        self.assertEqual("", turn("Hello"))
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
        self.assertEqual(gallery({})["items"][0]["title"], "Fresh eyes")

    def test_only_user_can_remove_locked_goal(self):
        dispatch("codex", "shape_goal", dict(PLAN, hidden=False))
        goal, = gallery({})["goals"]
        self.now.return_value += 86400*365
        with self.assertRaises(ValueError):
            dispatch("codex", "shape_goal", dict(action="retire", id=goal["id"], source="conversation"))
        self.assertEqual(gallery({})["goals"], [goal])
        gallery(dict(action="retire", id=goal["id"]))
        dispatch("codex", "shape_goal", PLAN)
        self.assertFalse(gallery({})["goals"])

    def test_live_receipt_rescan_and_no_finding(self):
        lines = ["I ran my first Java program.", "Just a note."]
        # Receipts from a completed pre-upgrade review still count.
        with database() as db:
            for i, text in enumerate(lines):
                db.execute("INSERT INTO live VALUES (?,?,?,?,1)",
                           (history.evidence_key("conversation",text),str(i),"",NOW+86400))
        java = dict(title="Hello, World!", event="first Java run", story="You ran your first Java program.",
                    significance="Your code ran for the first time.", theme="Learning", motif="code")
        dispatch("codex","keep_moment",dict(java, source="conversation"))
        self.append(*lines)
        self.configure("codex-conversation")
        self.scan()
        self.judge.assert_not_called()
        gallery(dict(action="rescan"))
        with self.assertRaises(ValueError):
            gallery(dict(action="rescan"))
        state=self.scan(dict(java, record=0, quote=lines[0]))
        self.assertEqual(len(self.records()),2)
        self.assertEqual(state["pending"],1)
        self.assertEqual(state["items"],[])
        self.now.return_value+=86400
        self.assertEqual(gallery({})["items"][0]["title"],"Hello, World!")

    def test_idle_worker_and_restart(self):
        import threading
        done = threading.Event()
        self.append(*[f"I read book {i}" for i in range(18)])
        self.configure("codex-conversation")
        def result(*args):
            if self.judge.call_count == 3:
                done.set()
            return [],"Verified",1
        self.judge.side_effect=result
        stop=scanner.start("codex")
        try:
            self.assertTrue(done.wait(4))
        finally:
            stop.set()
        for _ in range(50):
            if gallery({})["history"][0]["status"]=="Caught up":
                break
            threading.Event().wait(.02)
        self.assertEqual(gallery({})["history"][0]["status"],"Caught up")
        self.assertFalse(scanner.scan_once("codex"))
        self.assertEqual(self.judge.call_count,3)

    def test_competing_workers_immutable_boundary_and_rewrite(self):
        self.append("I finished a Spanish novel.")
        self.configure("codex-conversation")
        def result(*args):
            self.assertFalse(scanner.scan_once("codex"))
            self.append("I skated.")
            return [dict(FINDING,quote="Spanish novel")],"Verified",1
        self.judge.side_effect=result
        self.assertEqual(len(self.scan()["items"]),1)
        self.judge.side_effect=None
        self.now.return_value+=31
        self.scan()
        self.assertEqual([r["text"] for r in self.records()],["I skated."])
        gallery(dict(action="rescan"))
        def change(*args):
            self.log.write_text("")
            self.append("I went sailing.")
            return [dict(FINDING,quote="Spanish novel")],"Verified",1
        self.judge.side_effect=change
        state=self.scan()
        self.assertIn("Source changed",state["history"][0]["status"])
        self.judge.side_effect=None
        self.now.return_value+=31
        self.scan()
        self.assertEqual(self.records()[0]["text"],"I went sailing.")

    def test_truncation_long_edits_and_no_repeated_history(self):
        self.append("X"*1250+" first")
        self.configure("codex-conversation")
        self.scan()
        self.assertTrue(self.records()[0]["text"].endswith(" first"))
        self.log.write_text(self.log.read_text().replace("first","later"))
        self.now.return_value+=31
        self.scan()
        self.assertTrue(self.records()[0]["text"].endswith(" later"))
        self.log.write_text("")
        self.now.return_value+=31
        self.scan()
        self.append("New after reset")
        self.now.return_value+=31
        self.scan()
        self.assertEqual(self.records()[0]["text"],"New after reset")

    def test_active_memory_file_progress(self):
        notes=self.home/"memories/MEMORY.md"
        notes.write_text("".join("Memory %d\n"%i for i in range(25)))
        self.configure("codex-memory")
        for i in range(4):
            self.scan()
            notes.write_text(notes.read_text()+f"Extra {i}\n")
        self.assertEqual(self.records()[0]["text"],"Memory 24")

    def test_profile_isolation(self):
        self.configure("codex-conversation")
        dispatch("codex","shape_goal",PLAN)
        with patch.dict(os.environ,CODEX_HOME=str(self.home/"other")):
            self.assertFalse(scanner.scan_once("codex"))
            self.assertFalse(gallery({})["sources"])
            self.configure("codex-memory")
            self.assertNotIn(PLAN["condition"],turn("Hi"))
            self.assertFalse(gallery({})["goals"])
        self.assertEqual(gallery({})["history"][0]["option"],"codex-conversation")
        self.assertEqual("", turn("Hi"))

    def test_specific_milestones_and_persistent_goals(self):
        self.configure("codex-conversation")
        self.append("I want to learn Java.", "I ran my first Java program.")
        lock=dict(record=0,action="plan",condition="Learn Java",title="Java",hidden=True,quote="I want to learn Java.")
        java=dict(record=1,quote="I ran my first Java program.",title="Hello, World!",story="You ran your first Java program.",
                  event="first Java program",significance="First working program",theme="Learning",motif="code")
        state=self.scan(lock,java)
        self.assertEqual(state["items"][0]["title"],java["title"])
        self.assertTrue(state["goals"][0]["hidden"])
        gallery(dict(action="rescan"))
        state=self.scan()
        self.assertEqual((len(state["goals"]),len(state["items"])),(1,1))

    def test_delete_and_suppress(self):
        self.configure("codex-conversation")
        self.append("I finished a Spanish novel.")
        finding=dict(FINDING,quote="Spanish novel")
        state=self.scan(finding)
        for action in ("delete","suppress"):
            gallery(dict(action=action,id=state["items"][0]["id"]))
            gallery(dict(action="rescan"))
            state=self.scan(finding)
            self.assertEqual(len(state["items"]),int(action=="delete"))

    def check_novel_outcome(self, text, *, completed=False, quote=None):
        condition = "Finish my first novel in Spanish"
        self.now.return_value = NOW - 86400
        dispatch("codex", "shape_goal", dict(PLAN, condition=condition, title=FINDING["title"]))
        self.now.return_value = NOW
        self.configure("codex-conversation")
        locked = gallery({})["goals"]
        self.assertEqual(len(locked), 1)
        self.append(text)
        finding = dict(FINDING, target=condition, quote=quote or text)
        state = self.scan(finding)
        self.assertEqual(len(state["items"]), int(completed))
        self.assertEqual(state["pending"], 0)
        self.assertEqual(state["goals"], [] if completed else locked)
        self.assertEqual(state["history"][0]["status"], "Caught up")
        self.now.return_value += scanner.POLL + 1
        self.scan(finding)
        self.judge.assert_called_once()
        if completed:
            gallery(dict(action="rescan"))
            rescanned = self.scan(finding)
            self.assertEqual(rescanned["history"][0]["status"], "Caught up")
            self.assertEqual(rescanned["items"], state["items"])
            self.assertEqual(rescanned["goals"], [])

    def test_novel_finished_once(self):
        self.check_novel_outcome("I finished my first novel in Spanish.", completed=True)

    def test_novel_nearly_finished(self):
        self.check_novel_outcome("I nearly finished my first novel in Spanish.")

    def test_novel_never_finished(self):
        self.check_novel_outcome("I never finished my first novel in Spanish.")

    def test_novel_plan_does_not_retry(self):
        self.check_novel_outcome("I want to finish my first novel in Spanish.")

    def test_novel_quote_omits_negation(self):
        self.check_novel_outcome("I haven't finished my first novel in Spanish.",
                                 quote="finished my first novel in Spanish")

    def test_novel_plan_does_not_block_another_finding(self):
        self.configure("codex-conversation")
        plan = "I want to read a Spanish novel."
        done = "I finished my first novel in Spanish."
        self.append(plan, "I nearly gave up. " + done)
        state = self.scan(dict(FINDING, quote=plan, day="2026-03-04"), dict(FINDING, record=1, quote=done))
        self.assertEqual([card["day"] for card in state["items"]], ["2026-03-05"])
        self.assertEqual(state["history"][0]["status"], "Caught up")

    def test_evidence_must_support_outcome(self):
        for text in ("Is it raining?", "I planted flowers."):
            self.log.write_text("")
            self.append(text)
            self.configure("codex-conversation")
            state=self.scan(dict(FINDING, quote=text))
            self.assertFalse(state["items"])
            self.assertIn("failed",state["history"][0]["status"])

    def test_hermes_idle_worker_starts_on_open_and_stops_on_unload(self):
        import threading
        from keepsake import register
        from unittest.mock import Mock
        context = Mock()
        register(context)
        hooks = dict(call.args for call in context.register_hook.call_args_list)
        self.configure("hermes-memory", agent="hermes")
        (self.home / "memories/MEMORY.md").write_text("I finished my Spanish novel.")
        done = threading.Event()
        def response(*args):
            done.set()
            return [dict(FINDING, quote="Spanish novel")], "Verified", 1
        self.judge.side_effect = response
        hooks["on_session_open"](platform="cli")
        try:
            self.assertTrue(done.wait(3))
            for _ in range(100):
                if gallery({}, "hermes")["items"]:
                    break
                threading.Event().wait(.01)
            self.assertEqual(len(gallery({}, "hermes")["items"]), 1)
            self.assertEqual(gallery({})["items"], [])
        finally:
            context.on_unload.call_args.args[0]()

    def test_source_deletion_and_privacy(self):
        from keepsake import register
        from unittest.mock import Mock
        context=Mock()
        register(context)
        deleted=dict(call.args for call in context.register_hook.call_args_list)["on_session_delete"]
        self.configure(agent="hermes",remove=True)
        def submit(session):
            text="I finished a Spanish novel in "+session
            data=dict(FINDING,source="conversation",day="2026-03-05")
            del data["record"]
            with database("hermes") as db:
                save(db, data, self.now.return_value, record=dict(file="live",session=history.digest(session),
                     hash=history.evidence_key("conversation",text)))
            self.now.return_value+=86400
        submit("first")
        submit("second")
        deleted(session_id="first",reason="archive")
        self.assertEqual(len(gallery({},"hermes")["links"]),2)
        deleted(session_id="first",reason="delete")
        self.assertEqual(len(gallery({},"hermes")["items"]),1)
        deleted(session_id="second",reason="delete")
        self.assertFalse(gallery({},"hermes")["items"])
        self.configure(agent="hermes")
        submit("third")
        deleted(session_id="third",reason="delete")
        state=gallery({},"hermes")
        self.assertEqual(len(state["items"]),1)
        link=state["links"][0]
        self.assertFalse(gallery(dict(action="erase",id=link["moment"],session=link["session"]),"hermes")["items"])

    def test_rescan_waits_for_inflight_work(self):
        self.configure("codex-conversation")
        self.append("I ran my first program.")
        def request(*args):
            self.assertEqual(gallery(dict(action="rescan"))["history"][0]["status"], "Queued")
            self.assertFalse(scanner.scan_once("codex"))
            return [], "Verified", 3
        self.judge.side_effect = request
        self.scan()
        self.judge.side_effect = None
        self.scan()
        self.assertEqual(self.judge.call_count, 2)
        self.assertFalse(scanner.scan_once("codex"))

    def test_full_resume_and_record_larger_than_batch(self):
        self.configure("codex-conversation")
        self.append("x" * 12000 + "I ran my first Java program.")
        self.scan()
        self.assertEqual(len(self.records()[0]["text"]), 12000)
        self.scan()
        self.assertEqual(self.records()[0]["text"], "I ran my first Java program.")
        gallery(dict(action="rescan"))
        self.scan()
        self.assertEqual(gallery({})["history"][0]["mode"], "full")
        self.assertEqual(len(self.records()[0]["text"]), 12000)
        self.assertIsNotNone(scanner.claim("codex", self.now.return_value))
        self.assertFalse(scanner.scan_once("codex"))
        self.now.return_value += scanner.LEASE + 1
        self.scan()
        self.assertEqual(self.records()[0]["text"], "I ran my first Java program.")
        self.assertEqual(self.judge.call_count, 4)
        self.assertEqual(gallery({})["history"][0]["mode"], "incremental")

    def test_rescan_preserves_edits_and_distinguishes_repeat_events(self):
        self.configure("codex-conversation")
        self.append("I finished a Spanish novel.", "I finished another Spanish novel.")
        a = dict(FINDING, quote="I finished a Spanish novel.", day="2025-01-01")
        b = dict(a, record=1, quote="I finished another Spanish novel.", day="2025-03-01")
        state = self.scan(a, b)
        self.assertEqual(len(state["items"]), 2)
        card = state["items"][0]
        gallery(dict(action="favorite", id=card["id"]))
        gallery(dict(action="edit", id=card["id"], title="My title", story="My own words.",
                     theme="Books", day="2025-02-25"))
        gallery(dict(action="rescan"))
        state = self.scan(a, dict(b, event="Reworded accomplishment"))
        edited, other = state["items"]
        self.assertEqual((edited["title"], edited["story"], edited["day"], edited["favorite"]),
                         ("My title", "My own words.", "2025-02-25", 1))
        gallery(dict(action="merge", id=edited["id"], other=other["id"], story="Both books."))
        gallery(dict(action="suppress", id=edited["id"]))
        gallery(dict(action="rescan"))
        self.assertFalse(self.scan(a, b)["items"])

    def test_chat_never_delays_the_worker(self):
        self.configure("codex-conversation")
        text = "I went for a walk."
        self.append(text)
        def check(*args):
            self.assertEqual(turn(text), "")
            return [], "Verified", 0
        self.judge.side_effect = check
        self.scan()
        self.assertEqual(turn(text), "")
        self.judge.side_effect = None
        self.append("A second walk.")
        self.now.return_value += 31
        self.assertEqual("", turn("A second walk."))
        self.scan()
        self.assertEqual(self.judge.call_count, 2)
        self.assertEqual(self.records()[0]["text"], "A second walk.")

    def test_hidden_goal_unlock_and_rescan_after_manual_removal(self):
        self.configure("codex-conversation")
        self.append("I want to finish a Spanish novel.", "I finished my Spanish novel.")
        lock = dict(record=0, action="plan", title="Learn Spanish", condition="Finish a Spanish novel",
                    hidden=True, quote="I want to finish a Spanish novel.")
        done = dict(FINDING, record=1, quote="I finished my Spanish novel.", target=lock["condition"])
        state = self.scan(lock, done)
        self.assertEqual(state["goals"], [])
        self.assertEqual(state["items"][0]["title"], "The last page")
        gallery(dict(action="rescan"))
        state = self.scan(lock, done)
        self.assertEqual(state["goals"], [])
        self.assertEqual(len(state["items"]), 1)
        with self.log.open("a") as f:
            print(json.dumps(dict(ts=NOW, text="I want to run a marathon.")),file=f)
        self.now.return_value += 31
        runner = dict(lock, title="Marathon", condition="Run a marathon", quote="I want to run a marathon.")
        goal, = self.scan(runner)["goals"]
        gallery(dict(action="retire",id=goal["id"]))
        gallery(dict(action="rescan"))
        self.assertEqual(self.scan(dict(runner, record=2, condition="Finish a marathon"))["goals"], [])

    def test_privacy_erasure_keeps_independent_evidence(self):
        self.configure("codex-conversation")
        with self.log.open("w") as f:
            for session in ("one", "two"):
                print(json.dumps(dict(ts=NOW,session_id=session,text="I finished a Spanish novel.")),file=f)
        finding = dict(FINDING, quote="I finished a Spanish novel.")
        state = self.scan(finding, dict(finding,record=1))
        self.assertEqual(len(state["links"]),2)
        link = state["links"][0]
        state = gallery(dict(action="erase",id=link["moment"],session=link["session"]))
        self.assertEqual(len(state["items"]),1)
        self.assertNotIn(FINDING["story"],json.dumps(state))
        gallery(dict(action="rescan"))
        self.scan()
        self.assertEqual(len(self.records()),1)


if __name__ == "__main__":
    unittest.main()
