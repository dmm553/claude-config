"""SubagentStop hook: warns when a finished agent run used four fifths of its maxTurns or more."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from agent_usage import read_run


def max_turns(agent_type, cwd):
    # Claude Code lets a project's agent of the same name override the user's.
    for agents in (Path(cwd) / ".claude" / "agents", Path.home() / ".claude" / "agents"):
        definition = agents / f"{agent_type}.md"
        if definition.exists():
            frontmatter = definition.read_text().split("---")[1]
            for line in frontmatter.splitlines():
                key, _, value = line.partition(":")
                if key.strip() == "maxTurns":
                    return int(value)
            return None
    return None


def main():
    payload = json.load(sys.stdin)
    agent = payload["agent_type"]
    cap = max_turns(agent, payload["cwd"])
    if cap is None:
        return
    _, _, _, requests = read_run(Path(payload["agent_transcript_path"]))
    if len(requests) * 5 >= cap * 4:
        print(json.dumps({"systemMessage": f"{agent} used {len(requests)} of its {cap} turns. Check whether it finished."}))


if __name__ == "__main__":
    main()
