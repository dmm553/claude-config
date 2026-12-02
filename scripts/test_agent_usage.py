import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("agent_usage.py")


def usage(output, cache_write, cache_read, input_tokens=1):
    return {
        "input_tokens": input_tokens,
        "cache_creation_input_tokens": cache_write,
        "cache_read_input_tokens": cache_read,
        "output_tokens": output,
    }


def write_run(projects, agent_id, agent_type, model, requests):
    folder = projects / "-proj" / "session" / "subagents"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"agent-{agent_id}.meta.json").write_text(json.dumps({"agentType": agent_type}))
    lines = [{"type": "user", "timestamp": requests[0][1]}]
    for request_id, timestamp, request_usage, repeats in requests:
        for _ in range(repeats):
            lines.append({
                "type": "assistant",
                "requestId": request_id,
                "timestamp": timestamp,
                "message": {"model": model, "usage": request_usage},
            })
    (folder / f"agent-{agent_id}.jsonl").write_text("\n".join(json.dumps(line) for line in lines) + "\n")


def run(projects, *args):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--projects", str(projects), *args],
        capture_output=True, text=True, check=True,
    )
    return result.stdout


class AgentUsageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.projects = Path(self.tmp.name)
        write_run(self.projects, "a1", "searcher", "claude-haiku-5-5", [
            ("r1", "2026-11-02T10:00:00Z", usage(100, 1000, 0), 3),
            ("r2", "2026-11-02T10:01:00Z", usage(50, 10, 1000), 2),
        ])
        write_run(self.projects, "a2", "searcher", "claude-haiku-5-5", [
            ("r3", "2026-11-03T09:00:00Z", usage(20, 500, 0), 1),
        ])
        write_run(self.projects, "a3", "cold-reviewer", "claude-opus-5-5", [
            ("r4", "2026-10-30T09:00:00Z", usage(7, 900, 0), 1),
        ])

    def tearDown(self):
        self.tmp.cleanup()

    def test_totals_each_agent_counting_each_request_once(self):
        self.assertEqual(run(self.projects), (
            "agent          model             runs  requests  max requests  output  cache write  cache read  input\n"
            "cold-reviewer  claude-opus-5-5      1         1             1       7          900           0      1\n"
            "searcher       claude-haiku-5-5     2         3             2     170        1,510       1,000      3\n"
        ))

    def test_since_leaves_out_runs_that_started_earlier(self):
        self.assertEqual(run(self.projects, "--since", "2026-11-03"), (
            "agent     model             runs  requests  max requests  output  cache write  cache read  input\n"
            "searcher  claude-haiku-5-5     1         1             1      20          500           0      1\n"
        ))

    def test_since_dates_a_run_by_the_day_it_started(self):
        write_run(self.projects, "a4", "cold-reviewer", "claude-opus-5-5", [
            ("r5", "2026-11-02T23:59:00Z", usage(1, 1, 1), 1),
            ("r6", "2026-11-03T00:01:00Z", usage(1, 1, 1), 1),
        ])
        self.assertNotIn("cold-reviewer", run(self.projects, "--since", "2026-11-03"))

    def test_since_refuses_a_date_it_cannot_read(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--projects", str(self.projects), "--since", "2026-11-1"],
            capture_output=True, text=True,
        )
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("--since", result.stderr)

    def test_a_run_still_being_written_is_read_up_to_its_partial_line(self):
        transcript = self.projects / "-proj" / "session" / "subagents" / "agent-a3.jsonl"
        transcript.write_text(transcript.read_text() + '{"type": "assist')
        self.assertIn("cold-reviewer  claude-opus-5-5      1         1             1       7", run(self.projects))


if __name__ == "__main__":
    unittest.main()
