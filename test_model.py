import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from keepsake import model, scanner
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
