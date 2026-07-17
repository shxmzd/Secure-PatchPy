"""
Metrics summary for the real pilot run.

Reads real pilot artefacts from results/runs.

Writes:
    results/runs/real_pilot_metrics_summary.json
    results/runs/real_pilot_metrics_summary.csv
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


RUNS_DIR = Path("results/runs")

PARSE_RESULTS = RUNS_DIR / "real_pilot_parse_results.csv"
DUPLICATE_REPORT = RUNS_DIR / "real_pilot_duplicate_report.csv"
BANDIT_METADATA = RUNS_DIR / "real_pilot_bandit_scan_metadata.json"
NORMALIZED_FINDINGS = RUNS_DIR / "real_pilot_normalized_findings.csv"
TRIAGED_FINDINGS = RUNS_DIR / "real_pilot_triaged_findings.csv"
LLM_TRIAGE_RESULTS = RUNS_DIR / "real_pilot_llm_triage_results.csv"
PATCH_CANDIDATES = RUNS_DIR / "real_pilot_patch_candidates.csv"
PATCH_ATTEMPTS = RUNS_DIR / "real_pilot_patch_attempts.csv"
VERIFICATION_RESULTS = RUNS_DIR / "real_pilot_verification_results.csv"

OUTPUT_JSON = RUNS_DIR / "real_pilot_metrics_summary.json"
OUTPUT_CSV = RUNS_DIR / "real_pilot_metrics_summary.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}

    return json.loads(path.read_text(encoding="utf-8"))


def percent(numerator: int | float, denominator: int | float) -> float:
    if not denominator:
        return 0.0
    return round((numerator / denominator) * 100, 2)


def count_value(rows: list[dict[str, str]], field: str, value: str) -> int:
    return sum(
        1 for row in rows
        if str(row.get(field, "")).strip().lower() == value.lower()
    )


def summarize_real_pilot_metrics() -> dict[str, Any]:
    parse_rows = read_csv(PARSE_RESULTS)
    duplicate_rows = read_csv(DUPLICATE_REPORT)
    bandit_metadata = read_json(BANDIT_METADATA)
    normalized_rows = read_csv(NORMALIZED_FINDINGS)
    triaged_rows = read_csv(TRIAGED_FINDINGS)
    llm_rows = read_csv(LLM_TRIAGE_RESULTS)
    candidate_rows = read_csv(PATCH_CANDIDATES)
    patch_attempt_rows = read_csv(PATCH_ATTEMPTS)
    verification_rows = read_csv(VERIFICATION_RESULTS)

    total_generated_files = len(parse_rows)
    parse_valid = count_value(parse_rows, "parse_valid", "true")
    parse_invalid = total_generated_files - parse_valid

    duplicate_files = sum(
        1 for row in duplicate_rows
        if str(row.get("is_canonical", "")).strip().lower() == "false"
    )
    unique_files = total_generated_files - duplicate_files

    total_bandit_findings = int(bandit_metadata.get("total_findings", len(normalized_rows)))
    severity_counts = bandit_metadata.get("severity_counts", {})

    triaged_total = len(triaged_rows)
    retained = count_value(triaged_rows, "retain", "true")
    deprioritized = triaged_total - retained
    active_for_patching = count_value(triaged_rows, "active_for_patching", "true")

    llm_total = len(llm_rows)
    llm_valid = count_value(llm_rows, "valid_response", "true")
    llm_true_issue = count_value(llm_rows, "is_true_issue", "true")

    patch_candidates = len(candidate_rows)

    patch_attempts = len(patch_attempt_rows)
    patch_generated = count_value(patch_attempt_rows, "status", "generated")
    patch_parse_valid = count_value(patch_attempt_rows, "parse_valid", "true")

    verified = count_value(verification_rows, "decision", "Verified")
    target_remains = count_value(verification_rows, "decision", "Target remains")
    regression = count_value(verification_rows, "decision", "Regression")
    invalid_patch = count_value(verification_rows, "decision", "Invalid patch")
    needs_review = count_value(verification_rows, "decision", "Needs review")

    metrics = {
        "run_label": "real_pilot",
        "generated_files": total_generated_files,
        "parse_valid": parse_valid,
        "parse_invalid": parse_invalid,
        "parse_success_rate_percent": percent(parse_valid, total_generated_files),
        "unique_files": unique_files,
        "duplicate_files": duplicate_files,
        "duplicate_rate_percent": percent(duplicate_files, total_generated_files),
        "bandit_total_findings": total_bandit_findings,
        "bandit_low": int(severity_counts.get("LOW", 0)),
        "bandit_medium": int(severity_counts.get("MEDIUM", 0)),
        "bandit_high": int(severity_counts.get("HIGH", 0)),
        "triaged_findings": triaged_total,
        "retained_findings": retained,
        "deprioritized_findings": deprioritized,
        "active_for_patching": active_for_patching,
        "llm_triaged": llm_total,
        "llm_valid_responses": llm_valid,
        "llm_valid_response_rate_percent": percent(llm_valid, llm_total),
        "llm_true_issues": llm_true_issue,
        "patch_candidates": patch_candidates,
        "patch_attempts": patch_attempts,
        "patch_generated": patch_generated,
        "patch_generation_rate_percent": percent(patch_generated, patch_attempts),
        "patch_parse_valid": patch_parse_valid,
        "patch_parse_valid_rate_percent": percent(patch_parse_valid, patch_attempts),
        "verified_patches": verified,
        "target_remains": target_remains,
        "regressions": regression,
        "invalid_patches": invalid_patch,
        "needs_review": needs_review,
        "verified_patch_success_rate_percent": percent(verified, patch_attempts),
        "target_remains_rate_percent": percent(target_remains, patch_attempts),
        "regression_rate_percent": percent(regression, patch_attempts),
        "invalid_patch_rate_percent": percent(invalid_patch, patch_attempts),
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT_JSON.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with OUTPUT_CSV.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["metric", "value"])
        writer.writeheader()
        for key, value in metrics.items():
            writer.writerow({"metric": key, "value": value})

    return metrics