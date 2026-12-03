"""Repeatable baseline runner and metrics for retained scenario cases."""

import json
from pathlib import Path
from typing import Any

from .agent import TroubleshootingAgent
from .environment import NetworkState


CANONICAL_BASELINE_COMMAND = (
    ".\\.venv\\Scripts\\python.exe -m smart_campus_agent baseline "
    "--cases data/cases/baseline.json "
    "--output results/u0_baseline.json --summary results/u0_baseline_summary.json"
)
CANONICAL_EVALUATION_COMMAND = (
    ".\\.venv\\Scripts\\python.exe -m smart_campus_agent evaluate "
    "--cases data/cases/final_evaluation.json "
    "--output results/final_evaluation.json "
    "--summary results/final_evaluation_summary.json "
    "--compare results/u0_baseline.json"
)


def load_case(path: str | Path) -> dict[str, Any]:
    case_path = Path(path)
    with case_path.open("r", encoding="utf-8") as stream:
        case = json.load(stream)
    required = {
        "case_id",
        "task",
        "initial_state",
        "failed_actions",
        "expected_diagnosis",
        "expected_success",
    }
    missing = required - set(case)
    if missing:
        raise ValueError(f"{case_path} is missing fields: {sorted(missing)}")
    if set(case["initial_state"]) != {
        "wifi_connected",
        "valid_ip",
        "gateway_reachable",
        "dns_working",
        "internet_available",
    }:
        raise ValueError(f"{case_path} has an invalid initial_state schema")
    if any(type(value) is not bool for value in case["initial_state"].values()):
        raise ValueError(f"{case_path} initial_state values must be booleans")
    if not isinstance(case["failed_actions"], list):
        raise ValueError(f"{case_path} failed_actions must be a list")
    if not isinstance(case["expected_diagnosis"], str):
        raise ValueError(f"{case_path} expected_diagnosis must be a string")
    if type(case["expected_success"]) is not bool:
        raise ValueError(f"{case_path} expected_success must be a boolean")
    return case


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    # The evaluator keeps labels private from the agent decision loop.
    agent = TroubleshootingAgent(max_actions=case.get("max_actions", 8))
    result = agent.run(
        task=case["task"],
        initial_state=NetworkState(**case["initial_state"]),
        failed_actions=case["failed_actions"],
    )
    diagnosis_correct = result["first_diagnosis"] == case["expected_diagnosis"]
    verification_correct = (
        result["verification"]["passed"] is case["expected_success"]
    )
    selected = result["action_count"]
    effectful = sum(
        event.get("effect_applied", False)
        for event in result["trace"]
        if event.get("type") == "execution"
    )
    expanded = sum(
        event.get("expanded_states", 0)
        for event in result["trace"]
        if event.get("type") == "plan"
    )
    return {
        "case_id": case["case_id"],
        "comparison_key": case.get("comparison_key", case["case_id"]),
        "case_type": case.get("case_type", "unspecified"),
        "case_input": case,
        "expected_diagnosis": case["expected_diagnosis"],
        "observed_diagnosis": result["first_diagnosis"],
        "diagnosis_correct": diagnosis_correct,
        "expected_success": case["expected_success"],
        "terminal_status": result["terminal_status"],
        "task_success_condition_met": result["task_success"],
        "verification_correct": verification_correct,
        "actions_taken": result["actions_taken"],
        "action_count": selected,
        "total_action_cost": result["total_action_cost"],
        "valid_actions": result["valid_actions"],
        "valid_action_rate": result["valid_action_rate"],
        "effectful_actions": effectful,
        "action_effectiveness_rate": effectful / selected if selected else None,
        "search_states_expanded": expanded,
        "raw_agent_result": result,
        "selected_trace": result["trace"],
    }


def run_baseline(
    manifest_path: str | Path,
    measurement_command: str = CANONICAL_BASELINE_COMMAND,
    compare_path: str | Path | None = None,
) -> tuple[list[dict], dict[str, Any]]:
    manifest_file = Path(manifest_path)
    with manifest_file.open("r", encoding="utf-8") as stream:
        manifest = json.load(stream)
    case_paths = manifest.get("cases")
    if not isinstance(case_paths, list) or not case_paths:
        raise ValueError("Baseline manifest must contain a non-empty 'cases' list")

    records = [evaluate_case(load_case(path)) for path in case_paths]
    count_cases = len(records)
    total_actions = sum(record["action_count"] for record in records)
    valid_actions = sum(record["valid_actions"] for record in records)
    successful = sum(record["task_success_condition_met"] for record in records)
    diagnosis_correct = sum(record["diagnosis_correct"] for record in records)
    verification_correct = sum(record["verification_correct"] for record in records)
    total_cost = sum(record["total_action_cost"] for record in records)

    metrics = _summarize_records(records)
    summary = {
        "baseline_id": manifest.get("evaluation_id", "u0-initial-measurement"),
        "case_count": count_cases,
        "metrics": metrics,
        "totals": {
            "successful_cases": successful,
            "diagnoses_correct": diagnosis_correct,
            "valid_actions": valid_actions,
            "actions_selected": total_actions,
            "total_action_cost": total_cost,
            "verification_results_correct": verification_correct,
            "effectful_actions": sum(record["effectful_actions"] for record in records),
            "search_states_expanded": sum(record["search_states_expanded"] for record in records),
        },
        "metric_definitions": {
            "diagnostic_accuracy": "correct first diagnosis / all cases",
            "resolution_success_rate": "cases meeting verified connectivity goal / all cases",
            "valid_action_rate": "valid executed actions / all executed actions",
            "action_effectiveness_rate": "actions that changed the simulated state / all executed actions",
            "average_action_cost_per_case": "sum of action costs / all cases, including zero-action cases",
            "verification_accuracy": "terminal verification matching evaluator ground truth / all cases",
            "average_actions_per_case": "executed actions / all cases; lower is more efficient when success is maintained",
            "average_search_states_expanded": "UCS states expanded / all cases; lower is less search effort",
        },
        "measurement_command": measurement_command,
        "evidence_note": (
            "Each entry in the JSON array retains the exact case input, full raw "
            "result, and execution trace."
        ),
    }
    if compare_path is not None:
        old_records = read_records(compare_path)
        summary["baseline_comparison"] = compare_records(old_records, records)
    return records, summary


def _trace_for(record: dict) -> list[dict]:
    return record.get("selected_trace") or record.get("raw_agent_result", {}).get("trace", [])


def _summarize_records(records: list[dict]) -> dict[str, float | None]:
    cases = len(records)
    selected = sum(record.get("action_count", 0) for record in records)
    valid = sum(record.get("valid_actions", 0) for record in records)
    effectful = sum(
        sum(
            event.get("effect_applied", False)
            for event in _trace_for(record)
            if event.get("type") == "execution"
        )
        for record in records
    )
    successful = sum(record.get("task_success_condition_met", False) for record in records)
    diagnosis_correct = sum(record.get("diagnosis_correct", False) for record in records)
    verification_correct = sum(record.get("verification_correct", False) for record in records)
    total_cost = sum(record.get("total_action_cost", 0) for record in records)
    expanded = sum(
        event.get("expanded_states", 0)
        for record in records
        for event in _trace_for(record)
        if event.get("type") == "plan"
    )
    return {
        "diagnostic_accuracy": diagnosis_correct / cases if cases else None,
        "resolution_success_rate": successful / cases if cases else None,
        "valid_action_rate": valid / selected if selected else None,
        "action_effectiveness_rate": effectful / selected if selected else None,
        "average_action_cost_per_case": total_cost / cases if cases else None,
        "verification_accuracy": verification_correct / cases if cases else None,
        "average_actions_per_case": selected / cases if cases else None,
        "average_search_states_expanded": expanded / cases if cases else None,
    }


def _agent_input(case: dict) -> dict:
    return {
        "task": case.get("task"),
        "initial_state": case.get("initial_state"),
        "failed_actions": case.get("failed_actions", []),
        "max_actions": case.get("max_actions", 8),
    }


def read_records(path: str | Path) -> list[dict]:
    """Read a JSON array, a single JSON record, or legacy line-delimited records."""
    content = Path(path).read_text(encoding="utf-8")
    if not content.strip():
        return []

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        records = []
        for line_number, line in enumerate(content.splitlines(), start=1):
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON results at {path}:{line_number}") from exc
    else:
        records = parsed if isinstance(parsed, list) else [parsed]

    if not all(isinstance(record, dict) for record in records):
        raise ValueError(f"Expected JSON objects in results file: {path}")
    return records


def compare_records(old_records: list[dict], new_records: list[dict]) -> dict[str, Any]:
    old_by_key = {record["case_id"]: record for record in old_records}
    new_by_key = {record.get("comparison_key", record["case_id"]): record for record in new_records}
    shared = sorted(set(old_by_key) & set(new_by_key))
    if not shared:
        raise ValueError("No comparable case IDs found between baseline and evaluation")

    comparisons = []
    old_subset = []
    new_subset = []
    for key in shared:
        old = old_by_key[key]
        new = new_by_key[key]
        old_case = old["case_input"]
        new_case = new["case_input"]
        if _agent_input(old_case) != _agent_input(new_case):
            raise ValueError(f"Agent-visible input changed for comparison case {key}")
        old_subset.append(old)
        new_subset.append(new)
        comparisons.append({
            "case_id": key,
            "agent_input_unchanged": True,
            "baseline_terminal_status": old["terminal_status"],
            "revised_terminal_status": new["terminal_status"],
            "baseline_success": old["task_success_condition_met"],
            "revised_success": new["task_success_condition_met"],
            "baseline_action_count": old["action_count"],
            "revised_action_count": new["action_count"],
            "baseline_action_cost": old["total_action_cost"],
            "revised_action_cost": new["total_action_cost"],
        })

    old_metrics = _summarize_records(old_subset)
    new_metrics = _summarize_records(new_subset)
    return {
        "matched_case_count": len(shared),
        "matched_cases": comparisons,
        "baseline_metrics_on_matched_cases": old_metrics,
        "revised_metrics_on_matched_cases": new_metrics,
        "delta_revised_minus_baseline": {
            key: (
                new_metrics[key] - old_metrics[key]
                if new_metrics[key] is not None and old_metrics[key] is not None
                else None
            )
            for key in old_metrics
        },
        "comparison_note": (
            "Task text, initial environment state, injected failures, and action limit "
            "match for every paired case. The revised evaluator expects DNS recovery "
            "success because the new alternate-DNS action is now available."
        ),
    }


def write_records(path: str | Path, records: list[dict]) -> None:
    """Write result records as a readable JSON array."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(records, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )


def write_summary(path: str | Path, summary: dict) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
