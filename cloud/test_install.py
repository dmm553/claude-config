"""Run: python3 -m unittest discover -s ~/.claude/cloud"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTALL = REPO / "cloud" / "install.py"


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def install(self):
        subprocess.run(["python3", "-I", str(INSTALL), str(REPO)], env={"HOME": str(self.home), "PATH": "/usr/bin:/bin"},
                       check=True, capture_output=True)
        return self.home / ".claude"

    def test_a_fresh_home_gets_the_rules_skills_agents_and_hooks(self):
        claude = self.install()
        self.assertEqual((claude / "CLAUDE.md").read_text(), (REPO / "CLAUDE.md").read_text())
        self.assertEqual((claude / "PRINCIPLES.md").read_text(), (REPO / "PRINCIPLES.md").read_text())
        self.assertTrue((claude / "skills" / "quick-review" / "SKILL.md").is_file())
        self.assertTrue((claude / "agents" / "searcher.md").is_file())
        self.assertTrue((claude / "scripts" / "context_ceiling.py").is_file())
        hooks = json.loads((claude / "settings.json").read_text())["hooks"]
        commands = [h["command"] for event in hooks.values() for group in event for h in group["hooks"]]
        self.assertEqual(sorted(hooks), ["PostToolUse", "SubagentStop", "WorktreeCreate"])
        self.assertTrue(all("$HOME/.claude/scripts/" in c for c in commands), commands)

    def test_an_existing_settings_file_keeps_its_hooks_and_gains_ours_once(self):
        theirs = {"type": "command", "command": "echo theirs"}
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "settings.json").write_text(json.dumps(
            {"model": "opus", "hooks": {"PostToolUse": [{"hooks": [theirs]}]}}))
        self.install()
        settings = json.loads((self.install() / "settings.json").read_text())
        post = [h["command"] for group in settings["hooks"]["PostToolUse"] for h in group["hooks"]]
        self.assertEqual(settings["model"], "opus")
        self.assertEqual(post, ["echo theirs", 'python3 -I "$HOME/.claude/scripts/context_ceiling.py"'])

    def test_an_existing_settings_file_keeps_its_allow_rules_and_gains_ours_once(self):
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "settings.json").write_text(json.dumps(
            {"permissions": {"allow": ["Bash(ls *)"], "deny": ["Bash(rm *)"]}}))
        self.install()
        permissions = json.loads((self.install() / "settings.json").read_text())["permissions"]
        self.assertEqual(permissions["deny"], ["Bash(rm *)"])
        self.assertEqual(permissions["allow"], [
            "Bash(ls *)",
            "Bash(gh api -X PUT repos/objectcomputing/dm-vault/pulls/*/merge*)",
            "Bash(gh api repos/objectcomputing/dm-vault/pulls *)",
        ])

    def test_only_tracked_files_are_copied_and_the_desktop_mod_is_left_out(self):
        claude = self.install()
        copied = sorted(str(p.relative_to(claude)) for p in claude.rglob("*")
                        if p.is_file() and p.parts[len(claude.parts)] in ("skills", "agents", "scripts"))
        tracked = subprocess.run(["git", "-C", str(REPO), "ls-files", "skills", "agents", "scripts"],
                                 check=True, capture_output=True, text=True).stdout.split()
        self.assertEqual(copied, sorted(t for t in tracked if not t.startswith("skills/auto-clear/")))
        self.assertTrue(any(t.startswith("skills/auto-clear/") for t in tracked))

    def test_the_cloud_machine_description_replaces_the_mac_one(self):
        claude = self.install()
        self.assertEqual((claude / "CLAUDE-environment.md").read_text(),
                         (REPO / "cloud" / "CLAUDE-environment.md").read_text())


if __name__ == "__main__":
    unittest.main()
