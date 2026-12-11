"""Install this repository's tracked rules, skills, agents, hooks, and permission allow rules into ~/.claude.

Usage: install.py <repo>   (a clone of this repository)
Only files git tracks are copied, so whatever a machine keeps untracked stays there.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

COPIED = ["CLAUDE.md", "PRINCIPLES.md", "skills", "agents", "scripts"]
SKIPPED = ["skills/auto-clear/"]


def tracked_files(repo):
    names = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--", *COPIED],
                           check=True, capture_output=True, text=True).stdout.split("\0")
    return [n for n in names if n and not any(n.startswith(s) for s in SKIPPED)]


def merge_settings(existing, added):
    hooks = existing.setdefault("hooks", {})
    for event, groups in added["hooks"].items():
        current = hooks.setdefault(event, [])
        current.extend(g for g in groups if g not in current)
    allow = existing.setdefault("permissions", {}).setdefault("allow", [])
    allow.extend(r for r in added.get("permissions", {}).get("allow", []) if r not in allow)
    return existing


def main(repo):
    repo, claude = Path(repo), Path.home() / ".claude"
    for name in tracked_files(repo):
        target = claude / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo / name, target)
    shutil.copy2(repo / "cloud" / "CLAUDE-environment.md", claude / "CLAUDE-environment.md")
    settings = claude / "settings.json"
    existing = json.loads(settings.read_text()) if settings.exists() else {}
    added = json.loads((repo / "cloud" / "settings.json").read_text())
    settings.write_text(json.dumps(merge_settings(existing, added), indent=2) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
