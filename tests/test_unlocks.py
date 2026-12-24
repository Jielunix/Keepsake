import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from keepsake import collection, model, playground, recognition, unlocks
from keepsake.journeys import JOURNEYS


class UnlockTests(unittest.TestCase):
    def test_scenarios_match_the_published_messages_and_outcomes(self):
        text = (playground.ROOT / "docs/UNLOCKS.md").read_text(encoding="utf-8")
        self.assertEqual(len(JOURNEYS), 6)
        for name, (goals, steps) in JOURNEYS.items():
            section = text.split("## " + name + "\n")[1].split("## ")[0]
            for title, condition, hidden in goals:
                self.assertIn(f"{'Hidden' if hidden else 'Grey'} — {title} — {condition}", section)
            rows = [line.split(" | ") for line in section.splitlines() if line.startswith("| ") and line[2].isdigit()]
            self.assertEqual([(row[1], row[2] == "Unlock") for row in rows],
                             [(message, goal is not None) for message, goal in steps])

    def test_simulation_uses_only_prior_context_and_replays_without_requests(self):
        # This stub returns a claim only at the seven predeclared completion steps.
        expected = {message: (steps[:i], goal) for _, steps in JOURNEYS.values()
                    for i, (message, goal) in enumerate(steps)}

        def answer(name, url, rules, data):
            self.assertEqual((name, url, rules), ("small", model.CODEX, recognition.RULES))
            self.assertEqual(set(data), {"created", "earlier", "message", "reported", "goals"})
            earlier, goal = expected[data["message"]]
            self.assertEqual(data["earlier"], [message for message, _ in earlier])
            self.assertTrue(data["goals"])
            for active in data["goals"]:
                self.assertEqual(set(active), {"id", "condition"})
            self.assertFalse({g["id"] for g in data["goals"]} & {g for _, g in earlier})
            if not goal:
                return [], "Verified", 10
            return [dict(goal=goal, day=data["reported"], quote=data["message"],
                         reason="In Print is confirmed." if goal == 2 else "Confirmed by the speaker.")], "Verified", 10

        request = dict(action="unlocks", model="small", provider="codex")
        with tempfile.TemporaryDirectory() as folder, patch.object(playground, "REVIEWS", Path(folder)), \
                patch.object(model, "request_findings", side_effect=answer) as ask, \
                patch.object(collection, "collection_path", side_effect=AssertionError("profile opened")):
            self.assertIn("error", playground.generate(dict(request, context="private text")))
            ask.assert_not_called()
            result = playground.generate(request)
            self.assertEqual(ask.call_count, 39)
            self.assertEqual(len(result["results"]), 45)
            report = Path(result["report"]).read_text(encoding="utf-8")
            self.assertIn(result["summary"], report)
            for phrase in ("7 correct unlocks", "45 messages reimported", "0 requeued", "0 duplicates",
                           "0 restored", "0 issues", "390 reported tokens"):
                self.assertIn(phrase, result["summary"])
            for phrase in ("In Print", JOURNEYS["Photography"][0][1][1], "private text"):
                self.assertNotIn(phrase, report + str(result))

    def test_invalid_evidence_keeps_usage_but_does_not_mark_message_reviewed(self):
        goals, steps = JOURNEYS["Photography"]
        claim = dict(goal=1, day="2026-07-02", quote="fabricated", reason="In Print")
        rows = []
        with patch.object(unlocks, "JOURNEYS", {"Photography": (goals, steps[:1])}), \
                patch.object(model, "request_findings", return_value=([claim], "Unverified", 17)):
            summary = unlocks.run("small", model.CODEX, lambda title, lines: rows.extend([title, *lines]))
        self.assertIn("Photography 1 · Error", rows)
        self.assertIn("Reason: No exact evidence in this message.", rows)
        self.assertIn("Tokens: 17 · Model ID: Unverified", rows[-1])
        self.assertNotIn("In Print", str(rows))
        self.assertIn("0 messages reimported", summary)
        self.assertIn("17 reported tokens", summary)

    def test_failed_request_wrong_goal_and_premature_unlock_are_distinct(self):
        goals, steps = JOURNEYS["Photography"]
        def claim(i, goal):
            return [dict(goal=goal, day=f"2026-07-0{i+2}", quote=steps[i][0],
                         reason="The speaker says it happened.")], "Verified", 1

        rows = []
        replies = [ValueError("Model mismatch"), ([], "Verified", 2), claim(2, 1),
                   ([], "Unverified", 0), claim(4, 2)]
        with patch.object(unlocks, "JOURNEYS", {"Photography": (goals, steps)}), \
                patch.object(model, "request_findings", side_effect=replies):
            summary = unlocks.run("small", model.CODEX, lambda title, lines: rows.append(title))
        self.assertEqual(len(rows), 8)
        for item in ("1 error", "1 premature", "1 missed", "1 wrong goal", "4 issues"):
            self.assertIn(item, summary)

    def test_rejects_bad_evidence_and_vetoes_mistaken_claims(self):
        with collection.database(memory=True) as db:
            db.execute("INSERT INTO settings VALUES ('conversation')")
            collection.shape_goal(db, dict(action="plan", source="conversation", title="Novel",
                                  condition="Finish the novel.", hidden=False), unlocks.START.timestamp())
            day = date(2026, 7, 7)
            claim = dict(goal=1, quote="finished", day=day.isoformat(), reason="The speaker finished.")
            for text in ("I nearly finished.", "My friend finished.", "I finished! Correction, just a chapter.",
                         "I never finished.", "I finished?"):
                self.assertIsNone(recognition.assess(db, [claim], text, day)[0])
            for when in (None, "2026-06-30", "2026-07-01", "2026-07-08"):
                self.assertIsNone(recognition.assess(db, [dict(claim, day=when)], "I finished.", day)[0])
            for bad in (dict(goal=2), dict(goal=True), dict(quote="fabricated"), dict(day="invalid"),
                        dict(goal=None), dict(extra=True), dict(reason=None)):
                with self.assertRaises(ValueError):
                    recognition.assess(db, [dict(claim, **bad)], "I finished.", day)
            self.assertEqual(len(collection.active_goals(db)), 1)
            self.assertFalse(db.execute("SELECT * FROM moments").fetchall())

    def test_hidden_goal_stays_private_until_due(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(collection, "collection_path",
                return_value=Path(folder)/"profile"/"collection.sqlite3"):
            clock = unlocks.START.timestamp() + 86400
            with collection.database() as db:
                db.execute("INSERT INTO settings VALUES ('conversation')")
                for title, condition, hidden in JOURNEYS["Photography"][0]:
                    collection.shape_goal(db, dict(action="plan", source="conversation", title=title,
                                          condition=condition, hidden=hidden), unlocks.START.timestamp())
            with patch.object(collection.time, "time", return_value=clock):
                state = collection.gallery({})
                self.assertNotIn("In Print", str(state))
                self.assertIn("On the Wall", str(state))
                with collection.database() as db:
                    message = JOURNEYS["Photography"][1][6][0]
                    finding = dict(goal=2, day="2026-07-02", quote=message, reason="A first publication.")
                    (key, card), _, quote = recognition.assess(db, [finding], message, date.fromtimestamp(clock))
                    self.assertEqual(quote, message)
                    self.assertEqual(len(collection.active_goals(db)), 2)
                    self.assertFalse(db.execute("SELECT * FROM moments").fetchall())
                    collection.save(db, dict(card, goal_id=key), clock)
                    due = db.execute("SELECT due FROM moments").fetchone()[0]
                self.assertGreater(due, clock)
                self.assertNotIn("In Print", str(collection.gallery({})))
            with patch.object(collection.time, "time", return_value=due):
                self.assertEqual([m["title"] for m in collection.gallery({})["items"]], ["In Print"])
                self.assertFalse(collection.gallery({})["notice"])
