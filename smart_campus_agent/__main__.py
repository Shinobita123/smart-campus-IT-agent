"""Command-line interface for running the troubleshooting agent."""

import argparse
import json
from pathlib import Path

from .agent import TroubleshootingAgent
from .baseline import (
    load_case,
    run_baseline,
    write_jsonl,
    write_summary,
)
from .environment import NetworkState


def _load_json(path: str) -> dict:
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="smart-campus-agent",
        description="Run a deterministic smart-campus network troubleshooting agent.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    run_parser = commands.add_parser("run", help="run one retained scenario")
    run_parser.add_argument("--case", required=True, help="scenario JSON file")

    baseline_parser = commands.add_parser(
        "baseline", help="run all cases listed in a baseline manifest"
    )
    baseline_parser.add_argument("--cases", required=True, help="baseline manifest JSON")
    baseline_parser.add_argument("--output", required=True, help="raw JSONL results path")
    baseline_parser.add_argument("--summary", required=True, help="summary JSON path")

    evaluation_parser = commands.add_parser(
        "evaluate", help="run retained evaluation cases and compare with U0"
    )
    evaluation_parser.add_argument("--cases", required=True, help="evaluation manifest JSON")
    evaluation_parser.add_argument("--output", required=True, help="raw JSONL results path")
    evaluation_parser.add_argument("--summary", required=True, help="summary JSON path")
    evaluation_parser.add_argument("--compare", required=True, help="retained U0 JSONL results")

    args = parser.parse_args()
    if args.command == "run":
        case = load_case(args.case)
        result = TroubleshootingAgent(case.get("max_actions", 8)).run(
            task=case["task"],
            initial_state=NetworkState(**case["initial_state"]),
            failed_actions=case["failed_actions"],
        )
        # Escaped JSON is safe on Windows consoles using legacy code pages.
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0

    command_parts = [
        ".\\.venv\\Scripts\\python.exe",
        "-m",
        "smart_campus_agent",
        args.command,
        "--cases",
        args.cases,
        "--output",
        args.output,
        "--summary",
        args.summary,
    ]
    compare_path = args.compare if args.command == "evaluate" else None
    if compare_path is not None:
        command_parts.extend(["--compare", compare_path])
    command = " ".join(command_parts)
    records, summary = run_baseline(args.cases, command, compare_path)
    write_jsonl(args.output, records)
    write_summary(args.summary, summary)
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    print(f"Raw cases and traces: {args.output}")
    print(f"Summary: {args.summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
