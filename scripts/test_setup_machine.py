import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SHIPPED = ["PRINCIPLES.md", "scripts/setup_machine.py", "scripts/cursor_principles_plugin.py",
           "scripts/git-hooks/post-commit", "scripts/git-hooks/post-merge"]
ENV = {"PATH": "/usr/bin:/bin", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


class SetupMachine(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)
        self.env = {**ENV, "HOME": str(self.home)}
        self.claude = self.home / ".claude"
        for name in SHIPPED:
            (self.claude / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / name, self.claude / name)
        self.git("init", "-q", "-b", "main")
        self.git("add", ".")
        self.git("commit", "-qm", "start")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.claude), *args], env=self.env, check=True, capture_output=True)

    def setup(self):
        subprocess.run(["python3", "-I", str(self.claude / "scripts" / "setup_machine.py")],
                       env=self.env, check=True, capture_output=True)

    def rule(self):
        return (self.home / ".cursor/plugins/local/principles/rules/principles.mdc").read_text()

    def test_gemini_reads_the_principles_through_a_link(self):
        self.setup()
        self.assertEqual((self.home / ".gemini" / "GEMINI.md").resolve(), (self.claude / "PRINCIPLES.md").resolve())

    def test_gemini_rules_already_on_the_machine_stay_and_grok_still_gets_its_plugin(self):
        (self.home / ".gemini").mkdir()
        (self.home / ".gemini" / "GEMINI.md").write_text("my own rules\n")
        self.setup()
        self.assertEqual((self.home / ".gemini" / "GEMINI.md").read_text(), "my own rules\n")
        self.assertIn("alwaysApply: true", self.rule())

    def test_a_second_run_succeeds(self):
        self.setup()
        self.setup()

    def test_a_commit_that_changes_the_principles_rebuilds_the_grok_plugin(self):
        self.setup()
        with open(self.claude / "PRINCIPLES.md", "a") as principles:
            principles.write("- a new rule\n")
        self.git("commit", "-qam", "new rule")
        self.assertTrue(self.rule().endswith("- a new rule\n"))

    def test_a_commit_that_leaves_the_principles_alone_keeps_the_grok_plugin(self):
        self.setup()
        before = self.rule()
        (self.claude / "PRINCIPLES.md").write_text("changed but not committed\n")
        self.git("commit", "-q", "--allow-empty", "-m", "other")
        self.assertEqual(self.rule(), before)

    def test_a_commit_in_a_worktree_keeps_the_grok_plugin(self):
        self.setup()
        before = self.rule()
        tree = self.home / "tree"
        self.git("worktree", "add", "-q", str(tree))
        with open(tree / "PRINCIPLES.md", "a") as principles:
            principles.write("- an unmerged rule\n")
        subprocess.run(["git", "-C", str(tree), "commit", "-qam", "unmerged"], env=self.env, check=True)
        self.assertEqual(self.rule(), before)

    def test_a_pull_that_leaves_the_principles_alone_keeps_the_grok_plugin(self):
        self.setup()
        before = self.rule()
        other = self.home / "other"
        subprocess.run(["git", "clone", "-q", str(self.claude), str(other)], env=self.env, check=True)
        subprocess.run(["git", "-C", str(other), "commit", "-q", "--allow-empty", "-m", "other"], env=self.env, check=True)
        (self.claude / "PRINCIPLES.md").write_text("changed but not committed\n")
        self.git("pull", "-q", "--ff-only", str(other), "main")
        self.assertEqual(self.rule(), before)

    def test_a_pull_that_changes_the_principles_rebuilds_the_grok_plugin(self):
        self.setup()
        other = self.home / "other"
        subprocess.run(["git", "clone", "-q", str(self.claude), str(other)], env=self.env, check=True)
        with open(other / "PRINCIPLES.md", "a") as principles:
            principles.write("- a pulled rule\n")
        subprocess.run(["git", "-C", str(other), "commit", "-qam", "pulled rule"], env=self.env, check=True)
        self.git("pull", "-q", "--ff-only", str(other), "main")
        self.assertTrue(self.rule().endswith("- a pulled rule\n"))


if __name__ == "__main__":
    unittest.main()
