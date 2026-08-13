#!/usr/bin/env python3
"""Validate and summarize measured local-model evaluation results."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

FIELDS = ("tool_calls", "file_reads", "unnecessary_file_reads", "prompt_tokens", "generated_tokens", "agent_invocations", "hallucinated_actions", "elapsed_seconds")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def summarize(doc: dict, scenario_ids: set[str]) -> dict:
    runs = doc.get("runs")
    environment = doc.get("environment")
    required_environment = {"opencode_version", "runtime", "model_artifact", "quantization", "context_limit"}
    if doc.get("system") not in {"original", "simplified"} or not isinstance(runs, list):
        raise ValueError("result needs system, model, environment, and runs")
    if not isinstance(environment, dict) or not required_environment <= environment.keys():
        raise ValueError("environment is missing reproducibility fields")
    seen: set[str] = set()
    for run in runs:
        sid = run.get("scenario_id")
        if sid not in scenario_ids or sid in seen:
            raise ValueError(f"unknown or duplicate scenario_id: {sid}")
        seen.add(sid)
        for flag in ("completed", "correct", "tests_passed"):
            if not isinstance(run.get(flag), bool):
                raise ValueError(f"{sid}: {flag} must be boolean")
        for field in FIELDS:
            value = run.get(field)
            if not isinstance(value, (int, float)) or value < 0:
                raise ValueError(f"{sid}: {field} must be non-negative")
    if seen != scenario_ids:
        raise ValueError(f"missing scenarios: {sorted(scenario_ids - seen)}")
    count = len(runs)
    return {
        "system": doc["system"], "model": doc.get("model", ""), "environment": environment, "runs": count,
        "completion_rate": sum(r["completed"] for r in runs) / count,
        "correctness_rate": sum(r["correct"] for r in runs) / count,
        "test_success_rate": sum(r["tests_passed"] for r in runs) / count,
        "medians": {field: statistics.median(r[field] for r in runs) for field in FIELDS},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("result", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--suite", type=Path, default=Path(__file__).with_name("scenarios.json"))
    args = parser.parse_args()
    ids = {s["id"] for s in load(args.suite)["scenarios"]}
    try:
        output = {"candidate": summarize(load(args.result), ids)}
        if args.compare:
            output["baseline"] = summarize(load(args.compare), ids)
    except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
        print(json.dumps({"status": "invalid", "error": str(exc)}))
        return 2
    output["status"] = "valid"
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
