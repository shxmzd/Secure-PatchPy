"""
Select real pilot findings for patching.

Reads:
    results/runs/real_pilot_triaged_findings.csv
    results/runs/real_pilot_llm_triage_results.csv

Writes:
    results/runs/real_pilot_patch_candidates.csv
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_TRIAGED_PATH = Path("results/runs/real_pilot_triaged_findings.csv")
DEFAULT_LLM_TRIAGE_PATH = Path("results/runs/real_pilot_llm_triage_results.csv")
DEFAULT_OUTPUT_PATH = Path("results/runs/real_pilot_patch_candidates.csv")


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def is_true(value: str) -> bool:
    return str(value).strip().lower() == "true"


def select_real_pilot_patch_candidates(
    triaged_path: Path = DEFAULT_TRIAGED_PATH,
    llm_triage_path: Path = DEFAULT_LLM_TRIAGE_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, int]:
    triaged_rows = read_csv(triaged_path)
    llm_rows = read_csv(llm_triage_path)

    llm_by_finding_id = {
        row.get("finding_id", ""): row
        for row in llm_rows
    }

    selected_rows: list[dict[str, str]] = []

    for row in triaged_rows:
        finding_id = row.get("finding_id", "")
        llm = llm_by_finding_id.get(finding_id)

        if not llm:
            continue

        active_for_patching = is_true(row.get("active_for_patching", ""))
        is_true_issue = is_true(llm.get("is_true_issue", ""))
        valid_response = is_true(llm.get("valid_response", ""))

        llm_priority = llm.get("priority", "").lower().strip()
        priority_allowed = llm_priority in {"high", "medium"}

        should_patch = (
            active_for_patching
            and valid_response
            and is_true_issue
            and priority_allowed
        )

        if not should_patch:
            continue

        selected = {
            "candidate_id": f"real_pilot_patch_candidate_{len(selected_rows) + 1:04d}",
            "finding_id": finding_id,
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
            "rule_priority": row.get("priority", ""),
            "llm_priority": llm_priority,
            "llm_rationale": llm.get("rationale", ""),
            "llm_recommended_action": llm.get("recommended_action", ""),
            "issue_text": row.get("issue_text", ""),
            "code": row.get("code", ""),
            "selected_for_patching": "True",
            "selected_at": datetime.now(timezone.utc).isoformat(),
        }

        selected_rows.append(selected)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "candidate_id",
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
        "issue_text",
        "code",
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