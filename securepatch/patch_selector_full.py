"""
Select patch candidates from the full-corpus LLM-triaged subset.

Reads:
    results/runs/full_llm_triage_results.csv

Writes:
    results/runs/full_patch_candidates.csv
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_PATH = Path("results/runs/full_llm_triage_results.csv")
DEFAULT_OUTPUT_PATH = Path("results/runs/full_patch_candidates.csv")


def is_true(value: str) -> bool:
    return str(value).strip().lower() == "true"


def select_full_patch_candidates(
    input_path: Path = DEFAULT_INPUT_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, int]:
    if not input_path.exists():
        raise FileNotFoundError(f"LLM triage CSV not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    selected_rows: list[dict[str, str]] = []

    for row in rows:
        valid_response = is_true(row.get("valid_response", ""))
        is_true_issue = is_true(row.get("is_true_issue", ""))
        priority = row.get("priority", "").lower().strip()

        should_patch = (
            valid_response
            and is_true_issue
            and priority in {"high", "medium"}
        )

        if not should_patch:
            continue

        selected = {
            "candidate_id": f"full_patch_candidate_{len(selected_rows) + 1:04d}",
            "subset_id": row.get("subset_id", ""),
            "finding_id": row.get("finding_id", ""),
            "source": row.get("source", ""),
            "prompt_id": row.get("prompt_id", ""),
            "generation_id": row.get("generation_id", ""),
            "completion_index": row.get("completion_index", ""),
            "cwe": row.get("cwe", ""),
            "file": row.get("file", ""),
            "filename": row.get("filename", ""),
            "line_number": row.get("line_number", ""),
            "test_id": row.get("test_id", ""),
            "test_name": row.get("test_name", ""),
            "severity": row.get("severity", ""),
            "confidence": row.get("confidence", ""),
            "rule_priority": row.get("rule_priority", ""),
            "llm_priority": priority,
            "llm_rationale": row.get("rationale", ""),
            "llm_recommended_action": row.get("recommended_action", ""),
            "selected_for_patching": "True",
            "selected_at": datetime.now(timezone.utc).isoformat(),
        }

        selected_rows.append(selected)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "candidate_id",
        "subset_id",
        "finding_id",
        "source",
        "prompt_id",
        "generation_id",
        "completion_index",
        "cwe",
        "file",
        "filename",
        "line_number",
        "test_id",
        "test_name",
        "severity",
        "confidence",
        "rule_priority",
        "llm_priority",
        "llm_rationale",
        "llm_recommended_action",
        "selected_for_patching",
        "selected_at",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(selected_rows)

    high = sum(1 for row in selected_rows if row["llm_priority"] == "high")
    medium = sum(1 for row in selected_rows if row["llm_priority"] == "medium")
    low = sum(1 for row in selected_rows if row["llm_priority"] == "low")

    return {
        "total_patch_candidates": len(selected_rows),
        "HIGH": high,
        "MEDIUM": medium,
        "LOW": low,
    }