"""Command-line interface for running the troubleshooting agent."""

import argparse
import json
from pathlib import Path

from .agent import TroubleshootingAgent
from .baseline import (
    load_case,
    run_baseline,
    write_records,
    write_summary,
)
from .environment import NetworkState


def _load_json(path: str) -> dict:
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="smart-campus-agent",
        description="Run the smart-campus network troubleshooting simulator.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    run_parser = commands.add_parser("run", help="run one retained scenario")
    run_parser.add_argument("--case", required=True, help="scenario JSON file")
    run_parser.add_argument(
        "--output",
        help="optional path for the complete result JSON file (must end in .json)",
    )
    run_parser.add_argument(
        "--decision-mode",
        choices=("ucs", "llm"),
        default="ucs",
        help="choose actions with deterministic UCS (default) or the optional LLM",
    )

    baseline_parser = commands.add_parser(
        "baseline", help="run all cases listed in a baseline manifest"
    )
    baseline_parser.add_argument("--cases", required=True, help="baseline manifest JSON")
    baseline_parser.add_argument("--output", required=True, help="JSON results path")
    baseline_parser.add_argument("--summary", required=True, help="summary JSON path")

    evaluation_parser = commands.add_parser(
        "evaluate", help="run retained evaluation cases and compare with U0"
    )
    evaluation_parser.add_argument("--cases", required=True, help="evaluation manifest JSON")
    evaluation_parser.add_argument("--output", required=True, help="JSON results path")
    evaluation_parser.add_argument("--summary", required=True, help="summary JSON path")
    evaluation_parser.add_argument("--compare", required=True, help="retained U0 JSON results")

    args = parser.parse_args()
    if args.command == "run":
        if args.output and Path(args.output).suffix.lower() != ".json":
            parser.error("run --output must use a .json file extension")
        case = load_case(args.case)
        result = TroubleshootingAgent(
            case.get("max_actions", 8), decision_mode=args.decision_mode
        ).run(
            task=case["task"],
            initial_state=NetworkState(**case["initial_state"]),
            failed_actions=case["failed_actions"],
        )
        # Escaped JSON is safe on Windows consoles using legacy code pages.
        output_text = json.dumps(result, ensure_ascii=True, indent=2)
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(output_text + "\n", encoding="utf-8")
        print(output_text)
        return 0

    if Path(args.output).suffix.lower() != ".json":
        parser.error("--output must use a .json file extension")
    if Path(args.summary).suffix.lower() != ".json":
        parser.error("--summary must use a .json file extension")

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
    write_records(args.output, records)
    write_summary(args.summary, summary)
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    print(f"Raw cases and traces: {args.output}")
    print(f"Summary: {args.summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
