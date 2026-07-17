import csv
from pathlib import Path


def read_csv_rows(input_csv: str | Path) -> list[dict]:
    """
    Read CSV rows as dictionaries.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _string_to_bool(value: object) -> bool:
    """
    Convert common CSV boolean values into Python bool.
    """
    return str(value).strip().lower() in {"true", "1", "yes"}


def select_patch_candidates(
    triaged_findings: list[dict],
    llm_triage_results: list[dict],
    max_candidates: int | None = None,
) -> list[dict]:
    """
    Select patch candidates using rule triage and LLM triage outputs.

    Selection criteria:
    - active_for_patching == true from rule triage
    - is_true_issue == true from LLM triage
    - priority is high or medium
    """
    llm_by_finding_id = {
        row["finding_id"]: row for row in llm_triage_results if row.get("finding_id")
    }

    candidates: list[dict] = []

    for finding in triaged_findings:
        finding_id = finding.get("finding_id", "")
        llm_result = llm_by_finding_id.get(finding_id)

        if not llm_result:
            continue

        active_for_patching = _string_to_bool(finding.get("active_for_patching"))
        is_true_issue = _string_to_bool(llm_result.get("is_true_issue"))
        priority = str(llm_result.get("priority", "")).lower()

        if not active_for_patching:
            continue

        if not is_true_issue:
            continue

        if priority not in {"high", "medium"}:
            continue

        candidate = {
            "candidate_id": f"patch_candidate_{len(candidates) + 1:04d}",
            "finding_id": finding_id,
            "sample_id": finding.get("sample_id", ""),
            "tool": finding.get("tool", ""),
            "rule_id": finding.get("rule_id", ""),
            "rule_name": finding.get("rule_name", ""),
            "severity": finding.get("severity", ""),
            "confidence": finding.get("confidence", ""),
            "cwe": finding.get("cwe", ""),
            "file_path": finding.get("file_path", ""),
            "line_start": finding.get("line_start", ""),
            "message": finding.get("message", ""),
            "code_snippet": finding.get("code_snippet", ""),
            "rule_triage_decision": finding.get("rule_triage_decision", ""),
            "rule_priority": finding.get("priority", ""),
            "llm_is_true_issue": llm_result.get("is_true_issue", ""),
            "llm_priority": llm_result.get("priority", ""),
            "llm_rationale": llm_result.get("rationale", ""),
            "selection_reason": (
                "Selected because rule triage marked it active for patching "
                "and LLM triage marked it as a likely true issue."
            ),
        }

        candidates.append(candidate)

        if max_candidates is not None and len(candidates) >= max_candidates:
            break

    return candidates


def write_patch_candidates_csv(candidates: list[dict], output_csv: str | Path) -> None:
    """
    Write selected patch candidates to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not candidates:
        output_path.write_text("", encoding="utf-8")
        return

    fieldnames = list(candidates[0].keys())

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(candidates)


def summarize_patch_candidates(candidates: list[dict]) -> dict[str, int]:
    """
    Summarize selected patch candidates.
    """
    summary = {
        "total_patch_candidates": len(candidates),
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0,
    }

    for candidate in candidates:
        severity = str(candidate.get("severity", "")).upper()
        if severity in summary:
            summary[severity] += 1

    return summary