"""PostToolUse hook: warns a session past its context handoff point.

A session-loop worker gets the shared `session_budget.py --hook`, at the handoff
point its prompt names. A
session the operator is driving gets more room, hears the warning once per step
past it rather than on every tool call, and is told to offer a handoff rather
than to commit, because the operator decides when to commit and every repeat is
re-paid by every later turn. The audit of 2026-11-03 found 57.7% of a week's
context read on turns already past 200,000.
"""

import argparse
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/session-loop/scripts"))
import session_budget as sb  # noqa: E402

OPERATOR_HANDOFF_AT = sb.DEFAULT_HANDOFF_AT
WARNING_STEP = 50_000
WORKER_OPENING = "one iteration of an unattended loop"


def worker_handoff_at(records):
    """The handoff point a loop worker's opening prompt names, or None for any other session."""
    for record in records:
        if record.get("type") != "user":
            continue
        content = (record.get("message") or {}).get("content")
        if isinstance(content, list):
            content = " ".join(block.get("text", "") for block in content if isinstance(block, dict))
        if not isinstance(content, str) or WORKER_OPENING not in content:
            return None
        named = re.search(r"--handoff-at (\d+)", content[content.rindex(WORKER_OPENING):])
        return int(named.group(1)) if named else OPERATOR_HANDOFF_AT
    return None


def operator_check(path, stats, warnings_dir):
    marker = os.path.join(warnings_dir, os.path.basename(path))
    if stats.turns == 0 or not sb.past_handoff_point(stats, OPERATOR_HANDOFF_AT):
        # A session that compacted back under the line hears it again when it
        # next crosses.
        if os.path.exists(marker):
            os.remove(marker)
        return 0

    step = (stats.ctx_end - OPERATOR_HANDOFF_AT) // WARNING_STEP
    try:
        with open(marker) as fh:
            if int(fh.read()) >= step:
                return 0
    except (IOError, OSError, ValueError):
        pass
    os.makedirs(warnings_dir, exist_ok=True)
    with open(marker, "w") as fh:
        fh.write(str(step))

    context = "{:,}".format(stats.ctx_end)
    sys.stderr.write(
        "This session is at %s context, past the %s handoff point, and every turn "
        "re-reads all of it. Finish the step you are on, then tell the operator the "
        "session is at %s and offer to write a handoff through the clear-task skill "
        "so the work can continue in a fresh session. If they choose to keep going "
        "here, carry on; you will hear this again only after another %s.\n"
        % (context, "{:,}".format(OPERATOR_HANDOFF_AT), context, "{:,}".format(WARNING_STEP)))
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--warnings-dir", default=os.path.expanduser("~/.claude/state/context-ceiling"))
    args = parser.parse_args()

    text = sys.stdin.read()
    # Every kind of bad input returns 0, as the shared hook does: a hook that
    # fails loudly turns a tool call the session was right to make into an error.
    try:
        path = json.loads(text).get("transcript_path")
        if not path:
            return 0
        records = sb.read_records(path)
        handoff_at = worker_handoff_at(records)
        if handoff_at is not None:
            sys.stdin = io.StringIO(text)
            return sb.hook_check(handoff_at)
        return operator_check(path, sb.session_stats(records), args.warnings_dir)
    except (ValueError, TypeError, AttributeError, IOError, OSError):
        return 0


if __name__ == "__main__":
    sys.exit(main())
