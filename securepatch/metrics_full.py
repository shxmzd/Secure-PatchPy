"""
Metrics summary for the full SecurePatch-Py experiment.

Reads:
    results/runs/full_generation_plan.csv
    results/runs/full_parse_results.csv
    results/runs/full_duplicate_report.csv
    results/runs/full_bandit_scan_metadata.json
    results/runs/full_normalized_findings.csv
    results/runs/full_triaged_findings.csv
    results/runs/full_patch_eval_subset.csv
    results/runs/full_llm_triage_results.csv
    results/runs/full_patch_candidates.csv
    results/runs/full_patch_attempts.csv
    results/runs/full_verification_results.csv

Writes:
    results/runs/full_metrics_summary.json
    results/runs/full_metrics_summary.csv
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


RUNS_DIR = Path("results/runs")

GENERATION_PLAN = RUNS_DIR / "full_generation_plan.csv"
PARSE_RESULTS = RUNS_DIR / "full_parse_results.csv"
DUPLICATE_REPORT = RUNS_DIR / "full_duplicate_report.csv"
BANDIT_METADATA = RUNS_DIR / "full_bandit_scan_metadata.json"
NORMALIZED_FINDINGS = RUNS_DIR / "full_normalized_findings.csv"
TRIAGED_FINDINGS = RUNS_DIR / "full_triaged_findings.csv"
PATCH_EVAL_SUBSET = RUNS_DIR / "full_patch_eval_subset.csv"
LLM_TRIAGE_RESULTS = RUNS_DIR / "full_llm_triage_results.csv"
PATCH_CANDIDATES = RUNS_DIR / "full_patch_candidates.csv"
PATCH_ATTEMPTS = RUNS_DIR / "full_patch_attempts.csv"
VERIFICATION_RESULTS = RUNS_DIR / "full_verification_results.csv"

OUTPUT_JSON = RUNS_DIR / "full_metrics_summary.json"
OUTPUT_CSV = RUNS_DIR / "full_metrics_summary.csv"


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


def count_distinct(rows: list[dict[str, str]], field: str) -> int:
    return len(
        {
            str(row.get(field, "")).strip()
            for row in rows
            if str(row.get(field, "")).strip()
        }
    )


def summarize_full_metrics() -> dict[str, Any]:
    generation_plan_rows = read_csv(GENERATION_PLAN)
    parse_rows = read_csv(PARSE_RESULTS)
    duplicate_rows = read_csv(DUPLICATE_REPORT)
    bandit_metadata = read_json(BANDIT_METADATA)
    normalized_rows = read_csv(NORMALIZED_FINDINGS)
    triaged_rows = read_csv(TRIAGED_FINDINGS)
    subset_rows = read_csv(PATCH_EVAL_SUBSET)
    llm_rows = read_csv(LLM_TRIAGE_RESULTS)
    candidate_rows = read_csv(PATCH_CANDIDATES)
    patch_attempt_rows = read_csv(PATCH_ATTEMPTS)
    verification_rows = read_csv(VERIFICATION_RESULTS)

    planned_generations = len(generation_plan_rows)
    unique_prompts = count_distinct(generation_plan_rows, "prompt_id")

    generated_files = len(parse_rows)
    parse_valid = count_value(parse_rows, "parse_valid", "true")
    parse_invalid = generated_files - parse_valid

    duplicate_files = sum(
        1 for row in duplicate_rows
        if str(row.get("is_canonical", "")).strip().lower() == "false"
    )
    duplicate_groups = count_distinct(duplicate_rows, "duplicate_group")
    unique_valid_files = parse_valid - duplicate_files

    total_bandit_findings = int(bandit_metadata.get("total_findings", len(normalized_rows)))
    severity_counts = bandit_metadata.get("severity_counts", {})
    test_id_counts = bandit_metadata.get("test_id_counts", {})

    triaged_total = len(triaged_rows)
    retained = count_value(triaged_rows, "retain", "true")
    deprioritized = triaged_total - retained
    active_for_patching = count_value(triaged_rows, "active_for_patching", "true")

    subset_total = len(subset_rows)
    subset_high = sum(1 for row in subset_rows if row.get("severity", "").upper() == "HIGH")
    subset_medium = sum(1 for row in subset_rows if row.get("severity", "").upper() == "MEDIUM")
    subset_unique_test_ids = count_distinct(subset_rows, "test_id")

    llm_total = len(llm_rows)
    llm_valid = count_value(llm_rows, "valid_response", "true")
    llm_true_issue = count_value(llm_rows, "is_true_issue", "true")
    llm_false_issue = llm_total - llm_true_issue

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
        "run_label": "full",
        "planned_generations": planned_generations,
        "unique_prompts": unique_prompts,
        "generated_files": generated_files,
        "parse_valid": parse_valid,
        "parse_invalid": parse_invalid,
        "parse_success_rate_percent": percent(parse_valid, generated_files),
        "valid_files_scanned": parse_valid,
        "unique_valid_files": unique_valid_files,
        "duplicate_files": duplicate_files,
        "duplicate_groups": duplicate_groups,
        "duplicate_rate_percent": percent(duplicate_files, parse_valid),
        "bandit_total_findings": total_bandit_findings,
        "bandit_low": int(severity_counts.get("LOW", 0)),
        "bandit_medium": int(severity_counts.get("MEDIUM", 0)),
        "bandit_high": int(severity_counts.get("HIGH", 0)),
        "bandit_unique_test_ids": len(test_id_counts),
        "triaged_findings": triaged_total,
        "retained_findings": retained,
        "deprioritized_findings": deprioritized,
        "retention_rate_percent": percent(retained, triaged_total),
        "active_for_patching": active_for_patching,
        "patch_eval_subset_size": subset_total,
        "patch_eval_subset_high": subset_high,
        "patch_eval_subset_medium": subset_medium,
        "patch_eval_subset_unique_test_ids": subset_unique_test_ids,
        "llm_triaged": llm_total,
        "llm_valid_responses": llm_valid,
        "llm_valid_response_rate_percent": percent(llm_valid, llm_total),
        "llm_true_issues": llm_true_issue,
        "llm_false_issues": llm_false_issue,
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