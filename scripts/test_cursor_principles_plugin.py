import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("cursor_principles_plugin.py")
PRINCIPLES = Path(__file__).resolve().parent.parent / "PRINCIPLES.md"


class CursorPrinciplesPlugin(unittest.TestCase):
    def test_a_home_gets_a_local_plugin_whose_always_applied_rule_is_principles_md(self):
        with tempfile.TemporaryDirectory() as home:
            subprocess.run(["python3", "-I", str(SCRIPT)], env={"HOME": home, "PATH": "/usr/bin:/bin"},
                           check=True, capture_output=True)
            plugin = Path(home) / ".cursor" / "plugins" / "local" / "principles"
            manifest = json.loads((plugin / ".cursor-plugin" / "plugin.json").read_text())
            self.assertEqual((manifest["name"], manifest["rules"]), ("principles", "./rules/"))
            self.assertEqual((plugin / "rules" / "principles.mdc").read_text(),
                             "---\ndescription: The operator's principles from ~/.claude/PRINCIPLES.md\n"
                             "alwaysApply: true\n---\n\n" + PRINCIPLES.read_text())


if __name__ == "__main__":
    unittest.main()
