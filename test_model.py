import json
import os
import re
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from keepsake import model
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

    def configure(self, name="small", **changes):
        return gallery(dict(dict(action="sources", sources=["conversation"], model=name,
                            appearance="dark", endpoint=model.endpoint()), **changes))

    def answer(self, findings):
        body = json.dumps({"findings": findings})
        self.response.read.return_value = json.dumps({"choices":[{"message":{"content":body}}]}).encode()

    def test_host_default_and_settings(self):
        self.assertEqual(gallery({})["preferences"], {"model":"", "endpoint":"", "appearance":"system", "interfaceTheme":"classic"})
        self.assertIn("keep_moment", self.configure("") and turn("Hello"))
        self.assertIn("discover_keepsake", self.configure() and turn("Hello"))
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
                  "phase": "final_answer", "text": json.dumps({"findings": [SAMPLE]})}}
        run.return_value.stdout = (json.dumps(answer) + '\n{"type":"turn.completed"}\n').encode()
        dispatch("codex", "discover_keepsake", EXCERPT)
        command, = run.call_args.args
        options = run.call_args.kwargs
        self.assertEqual(command[command.index("--model")+1], "gpt-6.2-sol")
        self.assertEqual(command[command.index("--sandbox")+1], "read-only")
        for flag in ("--ephemeral", "--ignore-user-config", "--no-subagents", "hooks", "plugins",
                     'model_reasoning_effort="low"'):
            self.assertIn(flag, command)
        self.assertNotIn(EXCERPT["evidence"], str(command))
        self.assertEqual(json.loads(options["input"])["excerpt"], EXCERPT["evidence"])
        self.assertFalse(Path(options["cwd"]).exists())
        self.assertEqual(gallery({})["pending"], 1)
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
                dispatch("codex", "discover_keepsake", EXCERPT)
        self.assertEqual(run.call_count, 4)
        self.assertEqual(gallery({})["pending"], 0)
        self.http.request.assert_not_called()

    def test_provider_live_and_cooldown(self):
        self.configure()
        self.answer([SAMPLE])
        dispatch("hermes", "discover_keepsake", EXCERPT)
        self.assertEqual(gallery({})["pending"], 1)
        self.assertEqual(turn("Hello"), "")
        dispatch("codex", "discover_keepsake", dict(EXCERPT,evidence="another dinner"))
        self.http.request.assert_called_once()
        method,path,body,headers = self.http.request.call_args.args
        self.assertEqual((method,path,json.loads(body)["model"]),("POST","/v1/chat/completions","small"))
        self.assertEqual(headers["Authorization"], "Bearer test-key")

    def test_skip_and_duplicate(self):
        self.configure()
        self.assertEqual(turn("urgent"), "")
        for text in ("private", "api_key: example", "Thanks!"):
            dispatch("codex","discover_keepsake",dict(EXCERPT,evidence=text))
        with self.assertRaises(ValueError):
            dispatch("codex","discover_keepsake",dict(EXCERPT,source="memory"))
        self.http.request.assert_not_called()
        for _ in range(2):
            dispatch("codex","discover_keepsake",EXCERPT)
        self.http.request.assert_called_once()
        self.assertFalse(gallery({})["pending"])

    def test_goal_and_revocation_during_request(self):
        self.configure()
        self.answer([{"action":"plan","title":"Good company","condition":"Host a supper"}])
        dispatch("codex","discover_keepsake",dict(EXCERPT,evidence="I plan to host a supper."))
        goal, = gallery({})["goals"]
        self.assertTrue(goal["hidden"])
        self.answer([dict(SAMPLE,goal_id=goal["id"])])
        self.http.request.side_effect = lambda *args: self.configure(sources=[])
        with self.assertRaises(ValueError):
            dispatch("codex","discover_keepsake",EXCERPT)
        self.assertFalse(gallery({})["pending"])

    def test_review_one_request_and_failed_batch_does_not_advance(self):
        self.configure(history=["codex-conversation"])
        (self.root/"history.jsonl").write_text(json.dumps({"ts":time.time(), "text":EXCERPT["evidence"]})+"\n")
        ticket = re.search(r"ticket (\w+) only",turn("Hello"))[1]
        self.response.status = 302
        with self.assertRaises(ValueError):
            dispatch("codex","review_keepsake",{"ticket":ticket})
        self.http.request.assert_called_once()
        self.response.status = 200
        self.answer([dict(SAMPLE,record=0,day="2023-01-01")])
        result = dispatch("codex","review_keepsake",{"ticket":ticket})
        self.assertNotIn(EXCERPT["evidence"],result)
        self.assertEqual(gallery({})["items"][0]["day"], "2023-01-01")
        self.assertEqual(self.http.request.call_count,2)

    def test_no_leaking_or_fallback(self):
        self.configure()
        for invalid in ("http://remote.example/v1","https://key@remote.example/v1","https://example.org/v1?key=x"):
            with patch.dict(os.environ, KEEPSAKE_MODEL_URL=invalid):
                self.assertFalse(model.endpoint())
        with patch.dict(os.environ, KEEPSAKE_MODEL_URL="https://changed.example/v1"):
            with self.assertRaises(ValueError):
                dispatch("codex","discover_keepsake",EXCERPT)
        self.http.request.assert_not_called()
        self.response.read.return_value=b"not json"
        with self.assertRaises(ValueError):
            dispatch("codex","discover_keepsake",EXCERPT)
        with self.assertRaises(ValueError):
            dispatch("codex","keep_moment",dict(SAMPLE,source="conversation"))
        self.assertEqual(gallery({})["pending"],0)
