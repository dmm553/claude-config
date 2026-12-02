"""Totals subagent token usage by agent type and model, from Claude Code's transcripts."""

import argparse
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

COLUMNS = ["agent", "model", "runs", "requests", "max requests", "output", "cache write", "cache read", "input"]
USAGE_FIELDS = {
    "output": "output_tokens",
    "cache write": "cache_creation_input_tokens",
    "cache read": "cache_read_input_tokens",
    "input": "input_tokens",
}


def read_lines(transcript):
    for text in transcript.read_text().splitlines():
        try:
            yield json.loads(text)
        except json.JSONDecodeError:
            # A run still being written can end in a partial line.
            continue


def read_run(transcript):
    meta = transcript.with_name(transcript.name.removesuffix(".jsonl") + ".meta.json")
    agent = json.loads(meta.read_text()).get("agentType", "unknown") if meta.exists() else "unknown"
    started = None
    requests = {}
    for line in read_lines(transcript):
        timestamp = line.get("timestamp")
        if timestamp and (started is None or timestamp < started):
            started = timestamp
        message = line.get("message") or {}
        # Every line of one request repeats the same usage, so keep one per request.
        if line.get("requestId") and message.get("usage"):
            requests[line["requestId"]] = message
    model = next(iter(requests.values()))["model"] if requests else "none"
    return agent, model, started, list(requests.values())


def totals(projects, since):
    rows = defaultdict(lambda: defaultdict(int))
    for transcript in sorted(projects.glob("**/subagents/agent-*.jsonl")):
        agent, model, started, requests = read_run(transcript)
        if since and (started is None or date.fromisoformat(started[:10]) < since):
            continue
        row = rows[(agent, model)]
        row["runs"] += 1
        row["requests"] += len(requests)
        row["max requests"] = max(row["max requests"], len(requests))
        for column, field in USAGE_FIELDS.items():
            row[column] += sum(message["usage"].get(field) or 0 for message in requests)
    return rows


def render(rows):
    table = [COLUMNS] + [
        [agent, model] + [f"{row[column]:,}" for column in COLUMNS[2:]]
        for (agent, model), row in sorted(rows.items())
    ]
    widths = [max(len(line[i]) for line in table) for i in range(len(COLUMNS))]
    return "".join(
        "  ".join(
            cell.ljust(width) if i < 2 else cell.rjust(width)
            for i, (cell, width) in enumerate(zip(line, widths))
        ).rstrip() + "\n"
        for line in table
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projects", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--since", type=date.fromisoformat, help="YYYY-MM-DD, by the day a run started, in UTC")
    args = parser.parse_args()
    print(render(totals(args.projects, args.since)), end="")


if __name__ == "__main__":
    main()
