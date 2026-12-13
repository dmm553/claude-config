"""Give Gemini and Grok on this machine the principles Claude loads from PRINCIPLES.md.

Run it once after cloning this repository into ~/.claude. The hooks it turns on
rebuild the Grok plugin whenever a commit or a pull changes PRINCIPLES.md.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main():
    gemini = Path.home() / ".gemini" / "GEMINI.md"
    gemini.parent.mkdir(exist_ok=True)
    if not gemini.exists() and not gemini.is_symlink():
        gemini.symlink_to(REPO / "PRINCIPLES.md")
    elif gemini.resolve() != (REPO / "PRINCIPLES.md").resolve():
        print(f"Left {gemini} as it is; link it to {REPO / 'PRINCIPLES.md'} for Gemini to follow the principles.",
              file=sys.stderr)
    subprocess.run([sys.executable, str(REPO / "scripts" / "cursor_principles_plugin.py")], check=True)
    subprocess.run(["git", "-C", str(REPO), "config", "core.hooksPath", "scripts/git-hooks"], check=True)


if __name__ == "__main__":
    main()
