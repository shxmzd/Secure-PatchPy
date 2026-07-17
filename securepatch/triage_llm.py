import csv
import json
from pathlib import Path


def read_triaged_findings_csv(input_csv: str | Path) -> list[dict]:
    """
    Read rule-triaged findings from CSV.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"Triaged findings CSV not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _simulate_llm_triage_for_finding(finding: dict) -> dict:
    """
    Development-only LLM triage simulator.

    This does not call a real LLM. It creates a strict JSON-like output
    so the rest of the pipeline can be tested before model integration.
    """
    severity = str(finding.get("severity", "")).upper()
    rule_id = finding.get("rule_id", "")
    cwe = finding.get("cwe", "")
    message = finding.get("message", "")
    code_snippet = finding.get("code_snippet", "")

    high_risk_rules = {
        "B102",  # exec used
        "B301",  # pickle
        "B302",
        "B303",
        "B304",
        "B305",
        "B306",
        "B307",  # eval
        "B602",  # subprocess shell=True
        "B603",
        "B604",
        "B605",
        "B606",
        "B607",
    }

    likely_true_issue = False
    priority = "medium"
    rationale = "Finding retained for review because scanner evidence indicates a possible security issue."
    assumptions = [
        "This is a development-only simulated LLM triage result.",
        "Final judgement requires manual review and scanner verification.",
    ]

    if severity == "HIGH":
        likely_true_issue = True
        priority = "high"
        rationale = (
            "High severity scanner finding. The issue should be treated as a likely "
            "true security concern until reviewed."
        )

    elif severity == "MEDIUM":
        likely_true_issue = True
        priority = "medium"
        rationale = (
            "Medium severity scanner finding. The issue is retained as a likely "
            "security concern for review and possible patching."
        )

    elif severity == "LOW":
        likely_true_issue = False
        priority = "low"
        rationale = (
            "Low severity scanner finding. The issue is deprioritized by the "
            "development triage simulator."
        )

    if rule_id in high_risk_rules:
        likely_true_issue = True
        priority = "high"
        rationale = (
            f"Rule {rule_id} is treated as high risk by the development simulator "
            "because it commonly relates to dangerous execution, deserialization, "
            "or command invocation patterns."
        )

    if not code_snippet:
        likely_true_issue = False
        priority = "medium"
        rationale = (
            "The scanner finding has no code snippet, so the simulator marks it "
            "as requiring human review."
        )

    return {
        "finding_id": finding.get("finding_id", ""),
        "sample_id": finding.get("sample_id", ""),
        "tool": finding.get("tool", ""),
        "rule_id": rule_id,
        "severity": severity,
        "confidence": finding.get("confidence", ""),
        "cwe": cwe,
        "message": message,
        "is_true_issue": likely_true_issue,
        "priority": priority,
        "rationale": rationale,
        "assumptions": assumptions,
        "needs_human_review": True,
        "llm_triage_mode": "development_simulator",
        "llm_response_valid": True,
    }


def run_development_llm_triage(triaged_findings: list[dict]) -> list[dict]:
    """
    Run development-only LLM triage simulation on triaged findings.
    """
    results: list[dict] = []

    for finding in triaged_findings:
        if finding.get("active_for_patching") == "true":
            results.append(_simulate_llm_triage_for_finding(finding))

    return results


def write_llm_triage_jsonl(results: list[dict], output_jsonl: str | Path) -> None:
    """
    Write LLM triage results to JSONL.
    """
    output_path = Path(output_jsonl)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(json.dumps(result) + "\n")


def write_llm_triage_csv(results: list[dict], output_csv: str | Path) -> None:
    """
    Write LLM triage results to CSV.

    The assumptions list is converted to a string for CSV output.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "finding_id",
        "sample_id",
        "tool",
        "rule_id",
        "severity",
        "confidence",
        "cwe",
        "message",
        "is_true_issue",
        "priority",
        "rationale",
        "assumptions",
        "needs_human_review",
        "llm_triage_mode",
        "llm_response_valid",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for result in results:
            row = dict(result)
            row["assumptions"] = " | ".join(result.get("assumptions", []))
            writer.writerow(row)


def summarize_llm_triage(results: list[dict]) -> dict[str, int]:
    """
    Summarize LLM triage results.
    """
    summary = {
        "total_llm_triaged": len(results),
        "likely_true_issue": 0,
        "likely_false_issue": 0,
        "priority_high": 0,
        "priority_medium": 0,
        "priority_low": 0,
        "valid_responses": 0,
        "invalid_responses": 0,
    }

    for result in results:
        if result.get("is_true_issue") is True:
            summary["likely_true_issue"] += 1
        else:
            summary["likely_false_issue"] += 1

        priority = result.get("priority", "")
        if priority == "high":
            summary["priority_high"] += 1
        elif priority == "medium":
            summary["priority_medium"] += 1
        elif priority == "low":
            summary["priority_low"] += 1

        if result.get("llm_response_valid") is True:
            summary["valid_responses"] += 1
        else:
            summary["invalid_responses"] += 1

    return summary