import csv
import json
from pathlib import Path


def _extract_sample_id_from_path(file_path: str) -> str:
    """
    Extract sample_id from generated Python filename.

    Example:
        data/generated/pilot/securityeval_test_001_c01.py
        -> securityeval_test_001_c01
    """
    return Path(file_path).stem


def _extract_cwe(finding: dict) -> str:
    """
    Extract CWE from Bandit finding when available.

    Bandit may store CWE as:
        {"id": 78, "link": "..."}
    """
    issue_cwe = finding.get("issue_cwe")

    if isinstance(issue_cwe, dict):
        cwe_id = issue_cwe.get("id")
        if cwe_id:
            return f"CWE-{cwe_id}"

    return ""


def normalize_bandit_findings(raw_json_path: str | Path) -> list[dict]:
    """
    Convert raw Bandit JSON output into the SecurePatch-Py common schema.
    """
    path = Path(raw_json_path)

    if not path.exists():
        raise FileNotFoundError(f"Bandit raw JSON not found: {path}")

    data = json.loads(path.read_text(encoding="utf-8"))
    findings = data.get("results", [])

    normalized: list[dict] = []

    for index, finding in enumerate(findings, start=1):
        file_path = finding.get("filename", "")
        sample_id = _extract_sample_id_from_path(file_path)
        rule_id = finding.get("test_id", "")
        line_number = finding.get("line_number", "")
        severity = str(finding.get("issue_severity", "")).upper()
        confidence = str(finding.get("issue_confidence", "")).upper()
        cwe = _extract_cwe(finding)

        finding_id = f"bandit_{rule_id}_{sample_id}_{line_number}_{index}"

        normalized.append(
            {
                "finding_id": finding_id,
                "condition": "C0",
                "sample_id": sample_id,
                "tool": "bandit",
                "rule_id": rule_id,
                "rule_name": finding.get("test_name", ""),
                "severity": severity,
                "confidence": confidence,
                "cwe": cwe,
                "file_path": file_path,
                "line_start": line_number,
                "line_end": finding.get("line_range", [line_number])[-1]
                if finding.get("line_range")
                else line_number,
                "message": finding.get("issue_text", ""),
                "code_snippet": finding.get("code", "").strip(),
            }
        )

    return normalized


def write_findings_csv(findings: list[dict], output_csv: str | Path) -> None:
    """
    Write normalized findings to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "finding_id",
        "condition",
        "sample_id",
        "tool",
        "rule_id",
        "rule_name",
        "severity",
        "confidence",
        "cwe",
        "file_path",
        "line_start",
        "line_end",
        "message",
        "code_snippet",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(findings)


def write_findings_jsonl(findings: list[dict], output_jsonl: str | Path) -> None:
    """
    Write normalized findings to JSONL.
    """
    output_path = Path(output_jsonl)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for finding in findings:
            file.write(json.dumps(finding) + "\n")


def summarize_normalized_findings(findings: list[dict]) -> dict[str, int]:
    """
    Summarize normalized findings.
    """
    summary = {
        "total_findings": len(findings),
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
    }

    for finding in findings:
        severity = finding.get("severity", "")
        if severity in summary:
            summary[severity] += 1

    return summary