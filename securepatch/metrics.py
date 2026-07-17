import csv
import json
from pathlib import Path
from typing import Any


def _read_csv_rows(path: str | Path) -> list[dict]:
    """
    Read CSV rows. If the file does not exist, return an empty list.
    """
    file_path = Path(path)

    if not file_path.exists():
        return []

    if file_path.stat().st_size == 0:
        return []

    with file_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _read_jsonl_rows(path: str | Path) -> list[dict]:
    """
    Read JSONL rows. If the file does not exist, return an empty list.
    """
    file_path = Path(path)

    if not file_path.exists():
        return []

    rows: list[dict] = []

    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            stripped = line.strip()
            if not stripped:
                continue
            rows.append(json.loads(stripped))

    return rows


def _safe_percentage(numerator: int, denominator: int) -> float:
    """
    Return a rounded percentage. If denominator is zero, return 0.0.
    """
    if denominator == 0:
        return 0.0

    return round((numerator / denominator) * 100, 2)


def _count_by_field(rows: list[dict], field: str) -> dict[str, int]:
    """
    Count rows grouped by one field.
    """
    counts: dict[str, int] = {}

    for row in rows:
        value = str(row.get(field, "")).strip()
        if not value:
            value = "UNKNOWN"
        counts[value] = counts.get(value, 0) + 1

    return counts


def build_metrics_summary(results_dir: str | Path = "results/runs") -> dict[str, Any]:
    """
    Build an end-to-end metrics summary from SecurePatch-Py run artefacts.
    """
    base = Path(results_dir)

    generation_metadata = _read_jsonl_rows(base / "development_generation_metadata.jsonl")
    parse_results = _read_csv_rows(base / "parse_results.csv")
    duplicate_report = _read_csv_rows(base / "duplicate_report.csv")
    normalized_findings = _read_csv_rows(base / "normalized_findings.csv")
    triaged_findings = _read_csv_rows(base / "triaged_findings.csv")
    manual_review = _read_csv_rows(base / "manual_review_template.csv")
    llm_triage = _read_csv_rows(base / "llm_triage_results.csv")
    patch_candidates = _read_csv_rows(base / "patch_candidates.csv")
    patch_attempts = _read_csv_rows(base / "patch_attempts.csv")
    verification_results = _read_csv_rows(base / "verification_results.csv")

    generated_total = len(generation_metadata)

    parse_valid = sum(1 for row in parse_results if row.get("parse_status") == "valid")
    parse_invalid = sum(1 for row in parse_results if row.get("parse_status") == "invalid")

    duplicate_total = len(duplicate_report)
    duplicate_files = sum(
        1 for row in duplicate_report if row.get("is_duplicate", "").lower() == "true"
    )
    unique_files = duplicate_total - duplicate_files

    c0_total_findings = len(normalized_findings)
    c0_severity_counts = _count_by_field(normalized_findings, "severity")

    triage_retained = sum(
        1 for row in triaged_findings if row.get("rule_triage_decision") == "retain"
    )
    triage_deprioritized = sum(
        1 for row in triaged_findings if row.get("rule_triage_decision") == "deprioritize"
    )
    triage_duplicates = sum(
        1 for row in triaged_findings if row.get("rule_triage_decision") == "duplicate"
    )
    triage_needs_review = sum(
        1 for row in triaged_findings if row.get("rule_triage_decision") == "needs_review"
    )
    triage_active_for_patching = sum(
        1 for row in triaged_findings if row.get("active_for_patching", "").lower() == "true"
    )

    manual_tp = sum(1 for row in manual_review if row.get("human_label", "").upper() == "TP")
    manual_fp = sum(1 for row in manual_review if row.get("human_label", "").upper() == "FP")
    manual_unclear = sum(
        1 for row in manual_review if row.get("human_label", "").upper() == "UNCLEAR"
    )
    manual_unlabeled = sum(
        1 for row in manual_review if row.get("human_label", "").strip() == ""
    )
    manual_precision_denominator = manual_tp + manual_fp
    estimated_precision = (
        round(manual_tp / manual_precision_denominator, 4)
        if manual_precision_denominator > 0
        else 0.0
    )

    llm_total = len(llm_triage)
    llm_true_issue = sum(
        1 for row in llm_triage if row.get("is_true_issue", "").lower() == "true"
    )
    llm_false_issue = llm_total - llm_true_issue
    llm_valid = sum(
        1 for row in llm_triage if row.get("llm_response_valid", "").lower() == "true"
    )
    llm_invalid = llm_total - llm_valid
    llm_priority_counts = _count_by_field(llm_triage, "priority")

    patch_candidate_total = len(patch_candidates)
    patch_candidate_severity_counts = _count_by_field(patch_candidates, "severity")

    patch_attempt_total = len(patch_attempts)
    patch_generated = sum(
        1 for row in patch_attempts if row.get("patch_status") == "generated"
    )
    patch_failed = sum(
        1 for row in patch_attempts if row.get("patch_status") == "failed"
    )

    verification_total = len(verification_results)
    verification_decision_counts = _count_by_field(verification_results, "decision")
    verified_count = verification_decision_counts.get("Verified", 0)
    target_remains_count = verification_decision_counts.get("Target remains", 0)
    regression_count = verification_decision_counts.get("Regression", 0)
    invalid_patch_count = verification_decision_counts.get("Invalid patch", 0)
    needs_review_count = verification_decision_counts.get("Needs review", 0)

    summary: dict[str, Any] = {
        "dataset": {
            "generated_samples": generated_total,
        },
        "parse_check": {
            "total_checked": len(parse_results),
            "valid": parse_valid,
            "invalid": parse_invalid,
            "parse_success_rate_percent": _safe_percentage(parse_valid, len(parse_results)),
        },
        "deduplication": {
            "total_files": duplicate_total,
            "unique_files": unique_files,
            "duplicate_files": duplicate_files,
            "duplicate_rate_percent": _safe_percentage(duplicate_files, duplicate_total),
        },
        "bandit_c0_scan": {
            "total_findings": c0_total_findings,
            "severity_counts": c0_severity_counts,
        },
        "rule_triage_c1": {
            "total_findings": len(triaged_findings),
            "retained": triage_retained,
            "deprioritized": triage_deprioritized,
            "duplicates": triage_duplicates,
            "needs_review": triage_needs_review,
            "active_for_patching": triage_active_for_patching,
            "active_for_patching_rate_percent": _safe_percentage(
                triage_active_for_patching,
                len(triaged_findings),
            ),
        },
        "manual_review": {
            "TP": manual_tp,
            "FP": manual_fp,
            "UNCLEAR": manual_unclear,
            "unlabeled": manual_unlabeled,
            "estimated_precision": estimated_precision,
        },
        "llm_triage_c2": {
            "total_llm_triaged": llm_total,
            "likely_true_issue": llm_true_issue,
            "likely_false_issue": llm_false_issue,
            "valid_responses": llm_valid,
            "invalid_responses": llm_invalid,
            "valid_response_rate_percent": _safe_percentage(llm_valid, llm_total),
            "priority_counts": llm_priority_counts,
        },
        "patch_candidate_selection": {
            "total_patch_candidates": patch_candidate_total,
            "severity_counts": patch_candidate_severity_counts,
        },
        "patch_generation_c3": {
            "total_patch_attempts": patch_attempt_total,
            "generated": patch_generated,
            "failed": patch_failed,
            "patch_generation_success_rate_percent": _safe_percentage(
                patch_generated,
                patch_attempt_total,
            ),
        },
        "verification_c4": {
            "total_verified_attempts": verification_total,
            "Verified": verified_count,
            "Target remains": target_remains_count,
            "Regression": regression_count,
            "Invalid patch": invalid_patch_count,
            "Needs review": needs_review_count,
            "verified_patch_success_rate_percent": _safe_percentage(
                verified_count,
                verification_total,
            ),
            "regression_rate_percent": _safe_percentage(
                regression_count,
                verification_total,
            ),
            "invalid_patch_rate_percent": _safe_percentage(
                invalid_patch_count,
                verification_total,
            ),
        },
    }

    return summary


def write_metrics_summary_json(summary: dict[str, Any], output_json: str | Path) -> None:
    """
    Write metrics summary to JSON.
    """
    output_path = Path(output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )


def _flatten_summary(
    summary: dict[str, Any],
    prefix: str = "",
) -> list[dict[str, str]]:
    """
    Flatten nested metrics into section, metric, value rows.
    """
    rows: list[dict[str, str]] = []

    for key, value in summary.items():
        current_key = f"{prefix}.{key}" if prefix else key

        if isinstance(value, dict):
            rows.extend(_flatten_summary(value, current_key))
        else:
            parts = current_key.split(".")
            section = parts[0]
            metric = ".".join(parts[1:]) if len(parts) > 1 else parts[0]

            rows.append(
                {
                    "section": section,
                    "metric": metric,
                    "value": str(value),
                }
            )

    return rows


def write_metrics_summary_csv(summary: dict[str, Any], output_csv: str | Path) -> None:
    """
    Write flattened metrics summary to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = _flatten_summary(summary)

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["section", "metric", "value"])
        writer.writeheader()
        writer.writerows(rows)