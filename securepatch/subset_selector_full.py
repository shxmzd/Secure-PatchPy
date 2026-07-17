"""
Select a feasible full-corpus subset for LLM triage and patching.

Reads:
    results/runs/full_triaged_findings.csv

Writes:
    results/runs/full_patch_eval_subset.csv

Default sample:
    50 active findings
    30 HIGH
    20 MEDIUM

Selection strategy:
    Balance by severity.
    Balance by source where possible.
    Diversify across Bandit test_id where possible.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_PATH = Path("results/runs/full_triaged_findings.csv")
DEFAULT_OUTPUT_PATH = Path("results/runs/full_patch_eval_subset.csv")


def is_true(value: str) -> bool:
    return str(value).strip().lower() == "true"


def stable_row_key(row: dict[str, str]) -> tuple[str, str, str, str, str]:
    return (
        row.get("source", ""),
        row.get("test_id", ""),
        row.get("prompt_id", ""),
        row.get("generation_id", ""),
        row.get("finding_id", ""),
    )


def round_robin_by_source_and_test_id(
    rows: list[dict[str, str]],
    target_count: int,
) -> list[dict[str, str]]:
    """
    Select rows while avoiding one test_id dominating the sample.
    Groups are source + test_id, then one row is taken from each group per round.
    """

    if target_count <= 0:
        return []

    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)

    for row in sorted(rows, key=stable_row_key):
        source = row.get("source", "unknown") or "unknown"
        test_id = row.get("test_id", "unknown") or "unknown"
        groups[(source, test_id)].append(row)

    group_keys = sorted(groups.keys())

    selected: list[dict[str, str]] = []

    while len(selected) < target_count:
        added_this_round = False

        for key in group_keys:
            if len(selected) >= target_count:
                break

            if groups[key]:
                selected.append(groups[key].pop(0))
                added_this_round = True

        if not added_this_round:
            break

    return selected


def select_full_patch_eval_subset(
    input_path: Path = DEFAULT_INPUT_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
    high_target: int = 30,
    medium_target: int = 20,
) -> dict[str, int]:
    if not input_path.exists():
        raise FileNotFoundError(f"Triaged findings CSV not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    active_rows = [
        row for row in rows
        if is_true(row.get("active_for_patching", ""))
    ]

    high_rows = [
        row for row in active_rows
        if row.get("severity", "").upper().strip() == "HIGH"
    ]

    medium_rows = [
        row for row in active_rows
        if row.get("severity", "").upper().strip() == "MEDIUM"
    ]

    selected_high = round_robin_by_source_and_test_id(high_rows, high_target)
    selected_medium = round_robin_by_source_and_test_id(medium_rows, medium_target)

    selected_rows = selected_high + selected_medium

    output_rows: list[dict[str, str]] = []

    for index, row in enumerate(selected_rows, start=1):
        out = dict(row)
        out.update(
            {
                "subset_id": f"full_patch_eval_{index:04d}",
                "subset_label": "full_patch_eval_50_diverse",
                "subset_reason": (
                    "active_for_patching feasible patch evaluation subset "
                    "balanced by severity and diversified by source/test_id"
                ),
                "selected_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        output_rows.append(out)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(output_rows[0].keys()) if output_rows else [
        "subset_id",
        "subset_label",
        "subset_reason",
        "selected_at",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    selected_sallm = sum(1 for row in output_rows if row.get("source") == "SALLM")
    selected_securityeval = sum(1 for row in output_rows if row.get("source") == "SecurityEval")
    selected_test_ids = len(set(row.get("test_id", "") for row in output_rows))

    return {
        "active_available": len(active_rows),
        "high_available": len(high_rows),
        "medium_available": len(medium_rows),
        "selected_total": len(output_rows),
        "selected_high": len(selected_high),
        "selected_medium": len(selected_medium),
        "selected_SALLM": selected_sallm,
        "selected_SecurityEval": selected_securityeval,
        "selected_unique_test_ids": selected_test_ids,
    }