import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("agent_cap_warning.py")


def write_transcript(folder, requests):
    lines = [
        {"type": "assistant", "requestId": f"r{n}", "timestamp": "2026-11-02T10:00:00Z",
         "message": {"model": "claude-haiku-5-5", "usage": {"output_tokens": 1}}}
        for n in range(requests)
    ]
    path = folder / "agent-x.jsonl"
    path.write_text("\n".join(json.dumps(line) for line in lines) + "\n")
    return path


def write_agent(agents, name, max_turns):
    agents.mkdir(parents=True, exist_ok=True)
    cap = f"maxTurns: {max_turns}\n" if max_turns else ""
    (agents / f"{name}.md").write_text(f"---\nname: {name}\nmodel: haiku\n{cap}---\n\nBody.\n")


class AgentCapWarningTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home = root / "home"
        self.project = root / "project"
        self.project.mkdir()
        write_agent(self.home / ".claude" / "agents", "searcher", 15)

    def tearDown(self):
        self.tmp.cleanup()

    def hook(self, agent_type, requests):
        payload = {
            "hook_event_name": "SubagentStop",
            "agent_type": agent_type,
            "agent_transcript_path": str(write_transcript(Path(self.tmp.name), requests)),
            "cwd": str(self.project),
        }
        result = subprocess.run(
            [sys.executable, str(SCRIPT)], input=json.dumps(payload),
            capture_output=True, text=True, env={**os.environ, "HOME": str(self.home)},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_warns_when_a_run_reaches_four_fifths_of_its_cap(self):
        self.assertEqual(json.loads(self.hook("searcher", 12)), {
            "systemMessage": "searcher used 12 of its 15 turns. Check whether it finished.",
        })

    def test_stays_silent_below_four_fifths_of_its_cap(self):
        self.assertEqual(self.hook("searcher", 11), "")

    def test_stays_silent_for_an_agent_with_no_cap(self):
        self.assertEqual(self.hook("general-purpose", 40), "")

    def test_a_project_agent_overrides_the_users_agent_of_the_same_name(self):
        write_agent(self.project / ".claude" / "agents", "searcher", 30)
        self.assertEqual(self.hook("searcher", 12), "")

    def test_a_project_agent_with_no_cap_overrides_the_users_capped_agent(self):
        write_agent(self.project / ".claude" / "agents", "searcher", None)
        self.assertEqual(self.hook("searcher", 14), "")


if __name__ == "__main__":
    unittest.main()
