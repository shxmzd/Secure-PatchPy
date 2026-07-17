import csv
from pathlib import Path


def read_findings_csv(input_csv: str | Path) -> list[dict]:
    """
    Read normalized findings from CSV.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"Normalized findings CSV not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _triage_single_finding(finding: dict, seen_keys: set[tuple]) -> dict:
    """
    Apply deterministic rule-based triage to one finding.
    """
    severity = str(finding.get("severity", "")).upper()
    rule_id = finding.get("rule_id", "")
    file_path = finding.get("file_path", "")
    line_start = finding.get("line_start", "")
    code_snippet = finding.get("code_snippet", "")

    duplicate_key = (finding.get("tool", ""), rule_id, file_path, line_start)

    if duplicate_key in seen_keys:
        decision = "duplicate"
        priority = "low"
        reason = "Exact duplicate based on tool, rule, file, and line."
        active_for_patching = "false"
    else:
        seen_keys.add(duplicate_key)

        if not code_snippet:
            decision = "needs_review"
            priority = "medium"
            reason = "Missing code snippet, manual review required."
            active_for_patching = "false"

        elif severity == "HIGH":
            decision = "retain"
            priority = "high"
            reason = "High severity finding retained for review and possible patching."
            active_for_patching = "true"

        elif severity == "MEDIUM":
            decision = "retain"
            priority = "medium"
            reason = "Medium severity finding retained for review and possible patching."
            active_for_patching = "true"

        elif severity == "LOW":
            decision = "deprioritize"
            priority = "low"
            reason = "Low severity finding deprioritized by rule-based triage."
            active_for_patching = "false"

        else:
            decision = "needs_review"
            priority = "medium"
            reason = "Unknown severity, manual review required."
            active_for_patching = "false"

    triaged = dict(finding)
    triaged.update(
        {
            "triage_condition": "C1",
            "rule_triage_decision": decision,
            "priority": priority,
            "rule_triage_reason": reason,
            "active_for_patching": active_for_patching,
        }
    )

    return triaged


def apply_rule_triage(findings: list[dict]) -> list[dict]:
    """
    Apply deterministic rule-based triage to normalized findings.
    """
    seen_keys: set[tuple] = set()
    triaged_findings: list[dict] = []

    for finding in findings:
        triaged_findings.append(_triage_single_finding(finding, seen_keys))

    return triaged_findings


def write_triaged_findings_csv(triaged_findings: list[dict], output_csv: str | Path) -> None:
    """
    Write triaged findings to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not triaged_findings:
        output_path.write_text("", encoding="utf-8")
        return

    fieldnames = list(triaged_findings[0].keys())

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(triaged_findings)


def summarize_triage(triaged_findings: list[dict]) -> dict[str, int]:
    """
    Summarize rule-based triage results.
    """
    summary = {
        "total_findings_c0": len(triaged_findings),
        "retained": 0,
        "deprioritized": 0,
        "duplicates": 0,
        "needs_review": 0,
        "active_for_patching": 0,
    }

    for finding in triaged_findings:
        decision = finding.get("rule_triage_decision", "")

        if decision == "retain":
            summary["retained"] += 1
        elif decision == "deprioritize":
            summary["deprioritized"] += 1
        elif decision == "duplicate":
            summary["duplicates"] += 1
        elif decision == "needs_review":
            summary["needs_review"] += 1

        if finding.get("active_for_patching") == "true":
            summary["active_for_patching"] += 1

    return summary