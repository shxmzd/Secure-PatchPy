"""
Manual review template for full corpus triaged findings.

Reads:
    results/runs/full_triaged_findings.csv

Writes:
    results/runs/full_manual_review_template.csv
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_PATH = Path("results/runs/full_triaged_findings.csv")
DEFAULT_OUTPUT_PATH = Path("results/runs/full_manual_review_template.csv")


def create_full_review_template(
    input_path: Path = DEFAULT_INPUT_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, int]:
    if not input_path.exists():
        raise FileNotFoundError(f"Triaged findings CSV not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)

    review_rows: list[dict[str, str]] = []

    for row in rows:
        review_rows.append(
            {
                "finding_id": row.get("finding_id", ""),
                "source": row.get("source", ""),
                "prompt_id": row.get("prompt_id", ""),
                "generation_id": row.get("generation_id", ""),
                "completion_index": row.get("completion_index", ""),
                "cwe": row.get("cwe", ""),
                "filename": row.get("filename", ""),
                "line_number": row.get("line_number", ""),
                "test_id": row.get("test_id", ""),
                "test_name": row.get("test_name", ""),
                "severity": row.get("severity", ""),
                "confidence": row.get("confidence", ""),
                "priority": row.get("priority", ""),
                "retain": row.get("retain", ""),
                "active_for_patching": row.get("active_for_patching", ""),
                "issue_text": row.get("issue_text", ""),
                "code": row.get("code", ""),
                "human_label": "",
                "human_notes": "",
                "allowed_labels": "TP, FP, UNCLEAR",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "finding_id",
        "source",
        "prompt_id",
        "generation_id",
        "completion_index",
        "cwe",
        "filename",
        "line_number",
        "test_id",
        "test_name",
        "severity",
        "confidence",
        "priority",
        "retain",
        "active_for_patching",
        "issue_text",
        "code",
        "human_label",
        "human_notes",
        "allowed_labels",
        "created_at",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(review_rows)

    active_for_patching = sum(
        1 for row in review_rows
        if row["active_for_patching"].lower() == "true"
    )

    retained = sum(
        1 for row in review_rows
        if row["retain"].lower() == "true"
    )

    return {
        "total_review_rows": len(review_rows),
        "retained": retained,
        "active_for_patching": active_for_patching,
        "unlabeled": len(review_rows),
    }