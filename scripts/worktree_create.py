"""WorktreeCreate hook: make Claude Code's worktrees in <repo>/.worktrees/<name>.

Reads the hook's JSON from stdin and prints the worktree's absolute path, which
is the only thing the hook may write to stdout.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")


def git(cwd, *args, check=True):
    result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if check and result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise SystemExit(f"git {args[0]} failed")
    return result.stdout.strip() if result.returncode == 0 else None


def main_checkout(cwd):
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir", check=False)
    if common is None:
        raise SystemExit(f"{cwd} is not inside a git repository")
    common = Path(common)
    if common.name != ".git":
        raise SystemExit(f"{common} is not a checkout's .git folder")
    return common.parent


def base_ref(repo):
    default = git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD", check=False)
    if default is None:
        return "HEAD"
    # A failed fetch, such as one made offline, still leaves the last fetched copy.
    git(repo, "fetch", "--quiet", "origin", default.removeprefix("origin/"), check=False)
    return default


def create(payload):
    name = payload.get("name", "")
    if ".." in name or not NAME.fullmatch(name):
        raise SystemExit(f"refusing worktree name {name!r}: it must start with a letter or digit, "
                         "use only letters, digits, '.', '_', and '-', and hold no '..'")
    repo = main_checkout(payload["cwd"])
    path = repo / ".worktrees" / name
    if path.exists():
        if git(path, "rev-parse", "--show-toplevel", check=False) != str(path):
            raise SystemExit(f"{path} exists and is not a worktree")
        return path
    branch = f"claude/{name}"
    if git(repo, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False) is None:
        git(repo, "worktree", "add", "--quiet", "-b", branch, str(path), base_ref(repo))
    else:
        git(repo, "worktree", "add", "--quiet", str(path), branch)
    return path


if __name__ == "__main__":
    print(create(json.load(sys.stdin)))
