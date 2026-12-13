"""Write PRINCIPLES.md into a local Cursor plugin as an always-applied rule.

Grok in T3 Code skips ~/AGENTS.md but loads always-applied plugin rules. A
plugin rule needs frontmatter, so a symlink to PRINCIPLES.md cannot stand in
for it. The hooks in scripts/git-hooks run this again after every commit or
pull that changes PRINCIPLES.md.
"""
import json
from pathlib import Path

PRINCIPLES = Path(__file__).resolve().parent.parent / "PRINCIPLES.md"
FRONTMATTER = ("---\ndescription: The operator's principles from ~/.claude/PRINCIPLES.md\n"
               "alwaysApply: true\n---\n\n")


def main():
    plugin = Path.home() / ".cursor" / "plugins" / "local" / "principles"
    (plugin / ".cursor-plugin").mkdir(parents=True, exist_ok=True)
    (plugin / "rules").mkdir(exist_ok=True)
    manifest = {"name": "principles", "displayName": "Principles", "version": "1.0.0", "rules": "./rules/"}
    (plugin / ".cursor-plugin" / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (plugin / "rules" / "principles.mdc").write_text(FRONTMATTER + PRINCIPLES.read_text())


if __name__ == "__main__":
    main()
