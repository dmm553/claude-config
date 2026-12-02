import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("context_ceiling.py")
WORKER_PROMPT = "You are one iteration of an unattended loop. Seven rules govern how you work."
# The shape probed from a desktop session: the opening prompt arrives as a list
# of text blocks.
OPERATOR_PROMPT = [{"type": "text", "text": "where did my tokens go"}]


class ContextCeiling(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def transcript(self, *contexts, opening=OPERATOR_PROMPT):
        path = self.dir / "session.jsonl"
        lines = [{"type": "user", "message": {"role": "user", "content": opening}}]
        for n, context in enumerate(contexts):
            lines.append({"type": "assistant", "requestId": f"req_{n}", "message": {
                "id": f"msg_{n}", "model": "claude-opus-5-5",
                "usage": {"input_tokens": 0, "cache_creation_input_tokens": 0,
                          "cache_read_input_tokens": context, "output_tokens": 1}}})
        path.write_text("".join(json.dumps(line) + "\n" for line in lines))
        return path

    def run_hook(self, payload):
        text = payload if isinstance(payload, str) else json.dumps(payload)
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--warnings-dir", str(self.dir / "warned")],
            input=text, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    def hook(self, *contexts, opening=OPERATOR_PROMPT):
        return self.run_hook({"transcript_path": str(self.transcript(*contexts, opening=opening))})

    def test_an_operator_session_is_told_to_offer_the_handoff_not_to_commit(self):
        # The operator decides when to commit, so the worker's instruction to
        # commit unfinished work is the wrong one in a session they are driving.
        code, out, err = self.hook(40_000, 510_000)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("510,000", err)
        self.assertIn("500,000", err)
        self.assertIn("operator", err)
        self.assertIn("clear-task", err)
        self.assertNotIn("commit", err)

    def test_an_operator_session_is_silent_under_its_own_line(self):
        self.assertEqual(self.hook(490_000), (0, "", ""))

    def test_an_operator_session_hears_it_once_per_step_past_the_line(self):
        # Exit 2 on every tool call would put the same paragraph into every
        # later turn of a session the operator chose to keep going.
        self.assertEqual(self.hook(510_000)[0], 2)
        self.assertEqual(self.hook(510_000), (0, "", ""))
        self.assertEqual(self.hook(510_000, 549_000)[0], 0)
        self.assertEqual(self.hook(510_000, 551_000)[0], 2)

    def test_an_operator_session_that_compacted_hears_it_again(self):
        self.assertEqual(self.hook(510_000)[0], 2)
        self.assertEqual(self.hook(510_000, 60_000)[0], 0)
        self.assertEqual(self.hook(510_000, 60_000, 505_000)[0], 2)

    def test_a_worker_gets_the_shared_hooks_message_on_every_call(self):
        # A prompt that names no handoff point is held to the shared default.
        self.assertEqual(self.hook(180_000, opening=WORKER_PROMPT), (0, "", ""))
        for _ in range(2):
            code, out, err = self.hook(510_000, opening=WORKER_PROMPT)
            self.assertEqual((code, out), (2, ""))
            self.assertIn("500,000", err)
            self.assertIn("commit", err)

    def test_a_worker_is_held_to_the_handoff_point_its_prompt_names(self):
        # run-loop.sh --handoff-at writes the number into the worker's prompt
        # and nowhere else the hook can see.
        prompt = WORKER_PROMPT + "\n\n    python3 budget.py --self --handoff-at 230000\n"
        self.assertEqual(self.hook(200_000, opening=prompt), (0, "", ""))
        code, out, err = self.hook(231_000, opening=prompt)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("230,000", err)

    def test_a_number_quoted_in_the_handoff_does_not_move_the_workers_line(self):
        # run-loop.sh puts the handoff ahead of the contract, and a handoff can
        # quote the contract and the command an earlier run used.
        handoff = (f"The contract opens: {WORKER_PROMPT}\n"
                   "Relaunch it with run-loop.sh --handoff-at 300000.\n\n---\n\n")
        prompt = handoff + WORKER_PROMPT + "\n\n    python3 budget.py --self --handoff-at 230000\n"
        code, out, err = self.hook(240_000, opening=prompt)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("230,000", err)

    def test_a_worker_under_its_line_is_silent(self):
        self.assertEqual(self.hook(160_000, opening=WORKER_PROMPT), (0, "", ""))

    def test_bad_input_is_silently_ignored(self):
        self.assertEqual(self.run_hook("not json"), (0, "", ""))
        self.assertEqual(self.run_hook({"tool_name": "Bash"}), (0, "", ""))
        self.assertEqual(self.run_hook({"transcript_path": str(self.dir / "gone.jsonl")}), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
