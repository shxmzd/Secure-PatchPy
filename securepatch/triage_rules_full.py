"""
Rule-based triage for full corpus normalized Bandit findings.

Reads:
    results/runs/full_normalized_findings.csv

Writes:
    results/runs/full_triaged_findings.csv
"""

from __future__ import annotations

import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_PATH = Path("results/runs/full_normalized_findings.csv")
DEFAULT_OUTPUT_PATH = Path("results/runs/full_triaged_findings.csv")


def should_retain(severity: str) -> bool:
    return severity.upper().strip() in {"HIGH", "MEDIUM"}


def make_duplicate_key(row: dict[str, str]) -> str:
    """
    Duplicate key is exact by filename, test_id, line number, and code snippet.

    This preserves repeated benchmark completions as separate findings unless the
    same generated file has an identical repeated finding.
    """

    parts = [
        row.get("filename", ""),
        row.get("test_id", ""),
        row.get("line_number", ""),
        row.get("code", ""),
    ]

    raw = "|".join(parts)
    return hashlib.sha256(raw.encode("utf-8", errors="replace")).hexdigest()


def triage_full_corpus_findings(
    input_path: Path = DEFAULT_INPUT_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, int]:
    if not input_path.exists():
        raise FileNotFoundError(f"Normalized findings CSV not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)

    seen_keys: set[str] = set()
    triaged_rows: list[dict[str, str]] = []

    retained = 0
    deprioritized = 0
    duplicates = 0
    needs_review = 0
    active_for_patching = 0

    for row in rows:
        severity = row.get("severity", "").upper().strip()
        issue_text = row.get("issue_text", "").strip()
        code = row.get("code", "").strip()

        duplicate_key = make_duplicate_key(row)
        is_duplicate = duplicate_key in seen_keys
        seen_keys.add(duplicate_key)

        if is_duplicate:
            duplicates += 1

        retain = should_retain(severity)

        if retain:
            retained += 1
        else:
            deprioritized += 1

        review_needed = False
        review_reason = ""

        if not issue_text:
            review_needed = True
            review_reason = "Missing issue text"

        if not code:
            review_needed = True
            review_reason = "Missing code snippet"

        if review_needed:
            needs_review += 1

        active = retain and not is_duplicate and not review_needed

        if active:
            active_for_patching += 1

        if severity == "HIGH":
            priority = "high"
        elif severity == "MEDIUM":
            priority = "medium"
        else:
            priority = "low"

        triaged = dict(row)
        triaged.update(
            {
                "triage_method": "rules_full_v1",
                "retain": str(retain),
                "is_duplicate": str(is_duplicate),
                "duplicate_key": duplicate_key,
                "needs_review": str(review_needed),
                "review_reason": review_reason,
                "active_for_patching": str(active),
                "priority": priority,
                "triaged_at": datetime.now(timezone.utc).isoformat(),
            }
        )

        triaged_rows.append(triaged)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(triaged_rows[0].keys()) if triaged_rows else [
        "finding_id",
        "triage_method",
        "retain",
        "is_duplicate",
        "duplicate_key",
        "needs_review",
        "review_reason",
        "active_for_patching",
        "priority",
        "triaged_at",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(triaged_rows)

    return {
        "total_findings_c0": len(rows),
        "retained": retained,
        "deprioritized": deprioritized,
        "duplicates": duplicates,
        "needs_review": needs_review,
        "active_for_patching": active_for_patching,
    }