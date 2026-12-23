import io
import json
import os
import sqlite3
import subprocess
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from keepsake import experiments, model, observations, playground, scanner
from keepsake.collection import gallery, dispatch, turn

SAMPLE = {"title":"An open door", "story":"You invited the neighbors to dinner.",
          "theme":"Community", "event":"first supper", "motif":"cup",
          "significance":"First time hosting after moving to a new city."}
EXCERPT = {"source":"conversation", "evidence":"I hosted my first neighborhood supper."}


class ModelTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, KEEPSAKE_HOME=temp.name, CODEX_HOME=temp.name,
                         KEEPSAKE_MODEL_URL="https://model.example/v1/chat/completions",
                         KEEPSAKE_API_KEY="test-key")
        env.start()
        self.addCleanup(env.stop)
        fake = patch("keepsake.model.http.client.HTTPSConnection")
        self.http = fake.start().return_value
        self.addCleanup(fake.stop)
        self.response = self.http.getresponse.return_value
        self.response.status = 200
        self.answer([])
        self.text = EXCERPT["evidence"]
        (self.root/"history.jsonl").write_text(json.dumps({"ts":time.time(), "text":self.text})+"\n")
        self.sample = dict(SAMPLE, record=0, quote=self.text)

    def configure(self, name="small", **changes):
        return gallery(dict(dict(action="sources", sources=["conversation"], model=name,
                            appearance="dark", endpoint=model.endpoint(), background=bool(name),history=["codex-conversation"] if name else []), **changes))

    def answer(self, findings):
        body = json.dumps({"findings": findings})
        self.response.read.return_value = json.dumps({"choices":[{"message":{"content":body}}]}).encode()

    def test_host_default_and_settings(self):
        self.assertEqual(gallery({})["preferences"], {"model":"", "endpoint":"", "appearance":"system", "interfaceTheme":"classic"})
        self.assertIn("keep_moment", self.configure("") and turn("Hello"))
        self.assertIn("keep_moment", self.configure() and turn("Another message"))
        self.assertEqual(gallery({})["preferences"]["appearance"], "dark")
        with self.assertRaises(ValueError):
            self.configure(appearance="other")
        self.assertEqual(self.configure("", appearance="light")["preferences"]["appearance"], "light")
        self.assertNotIn("test-key", json.dumps(gallery({})))
        self.http.request.assert_not_called()

    @patch("keepsake.model.subprocess.run")
    def test_codex_choice_isolated_and_ephemeral(self, run):
        state = self.configure("gpt-6.2-sol", endpoint=model.CODEX)
        self.assertEqual(state["preferences"]["endpoint"], state["codexEndpoint"])
        self.assertEqual(gallery({})["preferences"]["model"], "gpt-6.2-sol")
        answer = {"type": "item.completed", "item": {"type": "agent_message",
                  "phase": "final_answer", "text": json.dumps({"findings": [self.sample]})}}
        run.return_value.stdout = (json.dumps(answer) + '\n{"type":"turn.completed"}\n').encode()
        scanner.scan_once("codex")
        command, = run.call_args.args
        options = run.call_args.kwargs
        self.assertEqual(command[command.index("--model")+1], "gpt-6.2-sol")
        self.assertEqual(command[command.index("--sandbox")+1], "read-only")
        for flag in ("--ephemeral", "--ignore-user-config", "--no-subagents", "hooks", "plugins",
                     'model_reasoning_effort="low"'):
            self.assertIn(flag, command)
        self.assertNotIn(EXCERPT["evidence"], str(command))
        self.assertEqual(json.loads(options["input"])["records"][0]["text"], EXCERPT["evidence"])
        self.assertFalse(Path(options["cwd"]).exists())
        self.assertEqual(len(gallery({})["items"]), 1)
        self.http.request.assert_not_called()

    @patch("keepsake.model.subprocess.run")
    def test_codex_errors_do_not_consume_evidence_or_fall_back(self, run):
        for name in ("--help", "model id", "x/y"):
            with self.assertRaises(ValueError):
                self.configure(name, endpoint=model.CODEX)
        self.configure("gpt-6.2-sol", endpoint=model.CODEX)
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("codex", 45),
                      subprocess.CalledProcessError(1, "codex"), None):
            run.side_effect = error
            run.return_value.stdout = b'{"type":"turn.failed"}'
            with self.assertRaisesRegex(ValueError, "No fallback"):
                model.discover("gpt-6.2-sol",model.CODEX,{},["book"])
        self.assertEqual(run.call_count, 4)
        self.assertEqual(gallery({})["pending"], 0)
        self.http.request.assert_not_called()

    def test_http_usage_and_identity(self):
        self.configure()
        self.answer([self.sample])
        payload = json.loads(self.response.read.return_value)
        payload.update(model="different-model",usage={"total_tokens":58})
        self.response.read.return_value=json.dumps(payload).encode()
        scanner.scan_once("codex")
        state=gallery({})
        self.assertEqual("Mismatch", state["history"][0]["verification"])
        self.assertFalse(state["items"])
        self.configure()
        payload["model"]="small"
        self.response.read.return_value=json.dumps(payload).encode()
        scanner.scan_once("codex")
        state=gallery({})
        self.assertEqual(state["history"][0]["verification"], "Verified")
        self.assertEqual(state["history"][0]["tokens"],58)
        self.assertEqual(len(state["items"]),1)
        method,path,body,headers=self.http.request.call_args.args
        self.assertEqual((method,path,json.loads(body)["model"]),("POST","/v1/chat/completions","small"))
        self.assertEqual(headers["Authorization"], "Bearer test-key")
        self.assertNotIn("test-key",json.dumps(state))

    def test_private_and_opt_in(self):
        with self.assertRaises(ValueError):
            self.configure(background=False)
        self.configure()
        text = "This is private. Please keep this out of my achievements."
        self.assertEqual(turn(text), "")
        (self.root/"history.jsonl").write_text(json.dumps({"text":text})+"\n")
        scanner.scan_once("codex")
        gallery({"action":"rescan"})
        scanner.scan_once("codex")
        self.http.request.assert_not_called()

    def test_revocation_during_request(self):
        self.configure()
        self.answer([self.sample])
        self.http.request.side_effect=lambda *args: gallery(dict(action="sources",sources=[]))
        scanner.scan_once("codex")
        self.assertFalse(gallery({})["items"])
        self.assertFalse(gallery({})["history"])

    def test_review_one_request_and_failed_batch_does_not_advance(self):
        self.configure()
        self.response.status=302
        scanner.scan_once("codex")
        self.http.request.assert_called_once()
        self.assertFalse(gallery({})["items"])
        self.response.status=200
        self.answer([dict(self.sample,day="2023-01-01")])
        self.configure()
        scanner.scan_once("codex")
        self.assertEqual(gallery({})["items"][0]["day"],"2023-01-01")
        self.assertEqual(gallery({})["history"][0]["verification"],"Unverified")
        self.assertEqual(self.http.request.call_count,2)

    def test_no_leaking_or_fallback(self):
        self.configure()
        for invalid in ("http://remote.example/v1","https://key@remote.example/v1","https://example.org/v1?key=x"):
            with patch.dict(os.environ, KEEPSAKE_MODEL_URL=invalid):
                self.assertFalse(model.endpoint())
        with patch.dict(os.environ, KEEPSAKE_MODEL_URL="https://changed.example/v1"):
            scanner.scan_once("codex")
        self.http.request.assert_not_called()
        self.response.read.return_value=b"not json"
        self.configure()
        scanner.scan_once("codex")
        self.assertFalse(gallery({})["items"])
        dispatch("codex","keep_moment",dict(SAMPLE,source="conversation"))
        self.assertEqual(gallery({})["pending"],1)

    def test_playground_codex_model_choices(self):
        request = dict(action="models", provider="codex")
        self.assertIn("error", playground.generate(request))
        cache = self.root / "models_cache.json"
        cache.write_text(json.dumps({"models": [
            dict(slug="fast", visibility="list"), dict(slug="hidden", visibility="hide"),
            dict(slug="--help", visibility="list"), dict(slug="fast", visibility="list"),
            dict(slug="large", visibility="list")]}))
        self.assertEqual(playground.generate(request), {"models": ["fast", "large"]})
        self.http.request.assert_not_called()

    def test_playground_server_model_choices(self):
        request = dict(action="models", provider="server")
        self.response.read.return_value = b'{"data":[{"id":"local/small:1"},{"id":null},{"id":"other"}]}'
        self.assertEqual(playground.generate(request), {"models": ["local/small:1", "other"]})
        method, path, body, headers = self.http.request.call_args.args
        self.assertEqual((method, path, body), ("GET", "/v1/models", None))
        self.assertEqual(headers["Authorization"], "Bearer test-key")
        self.response.status = 403
        self.assertIn("error", playground.generate(request))
        with patch.dict(os.environ, KEEPSAKE_MODEL_URL="https://chat/completions"):
            self.assertIn("error", playground.generate(request))
        self.assertEqual(self.http.request.call_count, 2)

    def test_playground_offline_examples(self):
        html = playground.page()
        self.http.request.assert_not_called()
        self.assertNotIn("test-key", html)
        for title in ("Off Script", "Across the Fork", "On the Wall"):
            self.assertIn(title, html)
        self.assertFalse(list(self.root.rglob("*.sqlite*")))

    def test_playground_checks_record_each_result(self):
        request = dict(action="checks", provider="server", model="small")
        finding = dict(kind="explicit", sensitive=False, direction=playground.PROGRAMMING,
                       record=0, quote="following tutorials", title="Independent build", motif="code",
                       condition="Run a tool of your own design.", near_miss="Copy an example.",
                       why="Build independently.")
        inferred = dict(finding, kind="inferred", prior=0, record=1, quote="a portfolio",
                        direction="Exhibit photographs", title="Secret title", condition="Secret condition")
        replies = [([finding], "Verified", 42), ([], "Verified", 14), ValueError("Model mismatch"),
                   ([], "Unverified", 11), ([inferred], "Verified", 28), ([], "Verified", 4),
                   ([], "Verified", 2), ([dict(kind="permission")], "Verified", 5)]
        with patch.object(playground, "REVIEWS", self.root), patch.object(model, "request_findings") as ask:
            ask.side_effect = replies * 2
            self.assertIn("error", playground.generate(dict(request, context="private message")))
            ask.assert_not_called()
            first = playground.generate(request)
            self.assertEqual(ask.call_count, 8)
            self.assertEqual([row["title"] for row in first["results"]],
                             ["Beginner · Match", "Experienced · Mismatch", "Vague aim · Error", "Routine messages · Match",
                              "Inferred · Match", "Repetition · Match", "Other person · Match", "Sensitive goal · Match"])
            for call in ask.call_args_list:
                self.assertEqual(call.args[:3], ("small", model.endpoint(), playground.RULES))
                self.assertEqual(set(call.args[3]), {"source", "direction", "records"})
            second = playground.generate(request)
            self.assertNotEqual(first["report"], second["report"])
            report = Path(first["report"]).read_text()
            for text in ("Independent build", finding["condition"], "Model mismatch", "Tokens: 42", "No proposal."):
                self.assertIn(text, report)
            self.assertNotIn("test-key", report)
            self.assertNotIn("private message", report)
            self.assertNotIn("Secret", report + str(first))

    def test_playground_designs_one_milestone_from_prior_evidence(self):
        request = dict(direction="I want to play live music.", context="What time is it?\nI only play at home.",
                       provider="server", model="small")
        finding = dict(kind="explicit", sensitive=False, direction=request["direction"],
                       record=1, quote="I only play at home.", title="Stage Lights", motif="record",
                       condition="Perform a song for an audience at an open mic.",
                       near_miss="Sign up for an open mic.", why="This takes your playing beyond home.")
        self.answer([finding])
        result = playground.generate(request)
        self.http.request.assert_called_once()
        messages = json.loads(self.http.request.call_args.args[2])["messages"]
        data = json.loads(messages[1]["content"])
        self.assertEqual(data["direction"], request["direction"])
        self.assertEqual([r["text"] for r in data["records"]], request["context"].splitlines())
        self.assertNotIn(finding["condition"], str(messages))
        self.assertEqual(result["proposal"]["condition"], finding["condition"])
        self.assertEqual(result["proposal"]["visibility"], "grey")
        self.assertEqual(result["proposal"]["observation"]["quote"], finding["quote"])
        self.assertFalse(list(self.root.rglob("*.sqlite*")))

    def test_playground_inference_and_permission(self):
        request = dict(provider="server", model="small", direction="",
                       context="I framed a print.\nI prepared a portfolio.")
        finding = dict(kind="inferred", sensitive=False, direction="Show my photographs",
                       prior=0, record=1, quote="I prepared a portfolio.", title="Opening", motif="camera",
                       condition="Show a print in public.", near_miss="Submit a print.", why="Reach new viewers.")
        self.answer([finding])
        result = playground.generate(request)
        self.assertEqual(result["decision"], "inferred")
        self.assertEqual(result["proposal"]["visibility"], "hidden")
        for first in ("I prepared a portfolio.", "When does the show open?"):
            self.assertEqual(playground.generate(dict(request, context=first+"\n"+finding["quote"]))["decision"], "wait")
        for prior in (True, -1, 1, 2):
            self.answer([dict(finding, prior=prior)])
            self.assertIn("error", playground.generate(request))
        self.answer([dict(finding, sensitive=True)])
        self.assertEqual(playground.generate(dict(request, allow_sensitive=True))["decision"], "wait")
        goal = "I’m working on recovery."
        request["context"] = goal + "\nI joined a support group."
        finding.pop("prior")
        self.answer([dict(finding, direction=goal, kind="explicit", sensitive=True, quote="I joined a support group.")])
        blocked = playground.generate(request)
        self.assertEqual(blocked["decision"], "permission")
        self.assertNotIn("Opening", str(blocked))
        self.assertIn("error", playground.generate(dict(request, allow_sensitive="yes")))
        self.assertEqual(playground.generate(dict(request, allow_sensitive=True))["decision"], "explicit")
        self.assertEqual(playground.generate(request)["decision"], "permission")
        self.assertFalse(list(self.root.rglob("*.sqlite*")))

    def test_playground_declines_unsupported_proposals(self):
        request = dict(direction="I want to exhibit photographs.", context="I only share with friends.",
                       provider="server", model="small")
        finding = dict(kind="explicit", sensitive=False, direction=request["direction"],
                       record=0, quote=request["context"], title="On the Wall", motif="camera",
                       condition="Show a print in public.", near_miss="Submit a print.", why="Reach new viewers.")
        for extra in ({"outcome": "I did it."}, {"provider": "https://unknown.example"}, {"context": " "}):
            self.assertIn("error", playground.generate(dict(request, **extra)))
        self.http.request.assert_not_called()
        self.assertIsNone(playground.generate(request)["proposal"])
        for change in (dict(record=True), dict(quote="Invented"), dict(earned=True), dict(motif="invalid"),
                       dict(direction="Invented"), dict(sensitive=0), dict(kind="unknown"), dict(visibility="grey"),
                       dict(condition=request["direction"]), dict(near_miss=finding["condition"])):
            with self.subTest(change=change):
                self.answer([dict(finding, **change)])
                self.assertIn("error", playground.generate(request))
        self.answer([finding, finding])
        self.assertIn("error", playground.generate(request))
        self.answer([dict(finding, quote="When is the show?")])
        self.assertIsNone(playground.generate(dict(request, context="When is the show?"))["proposal"])
        self.response.status = 500
        self.assertIn("error", playground.generate(request))

    def fictional_journal(self):
        trip = "Our family trip to Hobart was the highlight of my year."
        self.answer([
            dict(record=0, quote=observations.JOURNAL[0][1], purposes=["direction"]),
            dict(record=1, quote="the gallery", purposes=["memory"]),
            dict(record=2, quote="I submitted a print for the exhibition", purposes=["milestone"]),
            dict(record=3, quote=trip, purposes=["memory"]),
            dict(record=4, quote=observations.JOURNAL[4][1], purposes=["life_change"]),
            dict(record=5, quote=observations.JOURNAL[5][1], purposes=[]),
        ])
        return observations.trial("small", model.endpoint())["observations"]

    def test_observations_from_fictional_journal(self):
        kept = self.fictional_journal()
        self.http.request.assert_called_once()
        messages = json.loads(self.http.request.call_args.args[2])["messages"]
        self.assertNotIn("motif", messages[0]["content"])
        records = json.loads(messages[1]["content"])["records"]
        self.assertEqual([r["text"] for r in records], [text for _, text in observations.JOURNAL])
        self.assertEqual([(o["record"], o["purposes"]) for o in kept],
                         [(0, ["direction"]), (2, ["milestone"]), (3, ["memory"]), (4, ["life_change"])])
        self.assertEqual(kept[1]["quote"], observations.JOURNAL[2][1])
        self.assertEqual(kept[2], dict(source="fictional-journal", record=3, reported="2026-07-18",
                                       quote="Our family trip to Hobart was the highlight of my year.",
                                       purposes=["memory"]))
        self.assertFalse(list(self.root.rglob("*.sqlite*")))

    def test_observations_survive_correction_and_repeat_import(self):
        path = self.root / "journal.sqlite3"
        kept = self.fictional_journal()
        caption = "We almost booked Hobart again."
        with closing(sqlite3.connect(path)) as db, db:
            observations.store(db, kept)
            before = observations.read(db)
            trip = before[2]
            self.assertIn("Hobart", trip["summary"])
            observations.edit(db, trip["id"], caption=caption)
            corrected = trip["quote"].replace("Hobart", "Launceston")
            observations.edit(db, trip["id"], correction=corrected)
            after = observations.read(db)
            self.assertEqual(len(after), 4)
            self.assertIn("Launceston", after[2]["summary"])
            self.assertNotIn("Hobart", after[2]["summary"])
            self.assertEqual(after[2]["caption"], caption)
            self.assertEqual(after[2]["quote"], "Our family trip to Hobart was the highlight of my year.")
            self.assertEqual(after[:2] + after[3:], before[:2] + before[3:])

        with closing(sqlite3.connect(path)) as db, db:
            self.assertEqual(observations.read(db), after)
            observations.store(db, self.fictional_journal())
            self.assertEqual(observations.read(db), after)
        self.assertFalse(list(self.root.rglob("collection.sqlite3")))

    def test_observations_reject_invalid_edits(self):
        with closing(sqlite3.connect(":memory:")) as db:
            observations.store(db, self.fictional_journal())
            before = observations.read(db)
            key = before[0]["id"]
            for target, change in [(key, {"correction": " "}), (key, {"caption": 1}),
                                   (True, {"caption": "Wrong row"}), (-1, {"caption": "Missing"})]:
                with self.subTest(target=target, change=change), self.assertRaises(ValueError):
                    observations.edit(db, target, **change)
            self.assertEqual(observations.read(db), before)

    def test_observations_reject_unsupported_claims(self):
        valid = dict(record=0, quote=observations.JOURNAL[0][1], purposes=["direction"])
        for change in (dict(record=-1), dict(record=True), dict(record=1), dict(quote="Invented"),
                       dict(purposes=["award"]), dict(purposes="memory"), dict(title="A medal")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.answer([dict(valid, **change)])
                observations.trial("small", model.endpoint())

    def test_observations_keep_sources_for_retellings(self):
        journal = experiments.RETELLINGS
        findings = [dict(record=i, quote=text, purposes=["memory"]) for i, (_, text) in enumerate(journal)]
        self.answer(findings)
        result = observations.trial("small", model.endpoint(), journal)
        self.assertEqual([o["record"] for o in result["observations"]], [0, 2, 3])
        findings[2]["same_as"] = 0
        self.answer(findings)
        july, october = observations.trial("small", model.endpoint(), journal)["observations"]
        self.assertEqual([o["record"] for o in july["retellings"]], [1, 2])
        self.assertEqual(july["retellings"][1]["quote"], journal[2][1])
        self.assertEqual(october["record"], 3)
        with closing(sqlite3.connect(":memory:")) as db:
            observations.store(db, [july, october])
            first, second = observations.read(db)
            observations.edit(db, first["id"], correction="Our July trip was to Launceston.")
            observations.store(db, [july, october])
            updated, unchanged = observations.read(db)
            self.assertIn("Launceston", updated["summary"])
            self.assertEqual(updated["quote"], journal[0][1])
            self.assertEqual(updated["retellings"], july["retellings"])
            self.assertEqual(unchanged, second)
            self.assertIn("Hobart", unchanged["summary"])
        for invalid in (False, -1, 2, 3):
            findings[2]["same_as"] = invalid
            self.answer(findings)
            with self.assertRaises(ValueError):
                observations.trial("small", model.endpoint(), journal)

    def test_observation_experiments(self):
        def respond(method, path, body, headers):
            records = json.loads(json.loads(body)["messages"][1]["content"])["records"]
            if len(records) == 7:
                self.answer([dict(record=3, quote="I submitted a print", purposes=["milestone"])])
            elif len(records) == 4:
                self.answer([dict(record=i, quote=r["text"], purposes=["memory"]) for i, r in enumerate(records)])
            else:
                self.answer([])
        self.http.request.side_effect = respond
        with patch("sys.stdout", new_callable=io.StringIO) as output:
            experiments.run("small", model.endpoint())
        messages = [json.loads(call.args[2])["messages"] for call in self.http.request.call_args_list]
        self.assertEqual(len({m[0]["content"] for m in messages}), 1)
        sent = [json.loads(m[1]["content"])["records"] for m in messages]
        self.assertEqual(list(map(len, sent)), [7, 4, 6, 30, 60])
        self.assertEqual(sent[2], sent[3][:6])
        self.assertEqual(sent[3], sent[4][:30])
        self.assertEqual(len({r["text"] for r in sent[4]}), 60)
        self.assertIn("but it hasn't opened yet", output.getvalue())
        self.assertIn("milestone → " + experiments.DIFFICULT[3][1], output.getvalue())
        self.assertIn("[retelling of 0]", output.getvalue())
        self.assertIn("July trip: 2 observations, October trip: 1", output.getvalue())
