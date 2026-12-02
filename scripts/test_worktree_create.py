import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("worktree_create.py")


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


class WorktreeCreate(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp()).resolve()
        origin = self.dir / "origin"
        origin.mkdir()
        git(origin, "init", "-q", "-b", "main")
        git(origin, "commit", "-q", "--allow-empty", "-m", "on main")
        subprocess.run(["git", "clone", "-q", str(origin), str(self.dir / "repo")], check=True)
        self.repo = self.dir / "repo"
        git(origin, "commit", "-q", "--allow-empty", "-m", "newer on main")
        git(self.repo, "checkout", "-q", "-b", "local-work")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "only on this checkout")

    def hook(self, name, cwd=None):
        payload = {"hook_event_name": "WorktreeCreate", "name": name, "cwd": str(cwd or self.repo)}
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], input=json.dumps(payload),
                                capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    def test_makes_the_worktree_under_dot_worktrees_on_a_claude_branch_from_origins_default(self):
        code, out, err = self.hook("fix-login")

        path = self.repo / ".worktrees" / "fix-login"
        self.assertEqual((code, out), (0, f"{path}\n"), err)
        self.assertEqual(git(path, "branch", "--show-current"), "claude/fix-login")
        self.assertEqual(git(path, "log", "-1", "--format=%s"), "newer on main")
        self.assertFalse((self.repo / ".claude").exists())

    def test_from_inside_another_worktree_it_uses_the_main_checkouts_folder(self):
        self.hook("first")

        code, out, _ = self.hook("second", cwd=self.repo / ".worktrees" / "first")

        self.assertEqual((code, out), (0, f"{self.repo / '.worktrees' / 'second'}\n"))

    def test_a_name_already_in_use_gets_its_existing_worktree_back(self):
        self.hook("again")
        git(self.repo / ".worktrees" / "again", "commit", "-q", "--allow-empty", "-m", "kept")

        code, out, _ = self.hook("again")

        self.assertEqual((code, out), (0, f"{self.repo / '.worktrees' / 'again'}\n"))
        self.assertEqual(git(self.repo / ".worktrees" / "again", "log", "-1", "--format=%s"), "kept")

    def test_a_name_that_could_leave_the_folder_is_refused(self):
        for name in ["../escape", "a/b", ".hidden", "a..b", "", "x" * 101]:
            with self.subTest(name=name):
                code, out, err = self.hook(name)
                self.assertNotEqual(code, 0)
                self.assertEqual(out, "")
                self.assertIn("worktree name", err)
        self.assertFalse((self.repo / ".worktrees").exists())
        self.assertFalse((self.dir / "escape").exists())

    def test_outside_a_git_repository_it_fails(self):
        outside = self.dir / "plain"
        outside.mkdir()

        code, out, err = self.hook("anything", cwd=outside)

        self.assertNotEqual(code, 0)
        self.assertEqual(out, "")
        self.assertIn("not inside a git repository", err)


if __name__ == "__main__":
    unittest.main()
