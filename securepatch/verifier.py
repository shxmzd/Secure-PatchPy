import ast
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def read_patch_attempts_csv(input_csv: str | Path) -> list[dict]:
    """
    Read patch attempt records from CSV.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"Patch attempts CSV not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _parse_check_file(file_path: str | Path) -> tuple[str, str]:
    """
    Parse-check one Python file.

    Returns:
        (parse_status, error_message)
    """
    path = Path(file_path)

    if not path.exists():
        return "invalid", "File does not exist"

    try:
        source = path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(path))
        return "valid", ""

    except SyntaxError as exc:
        return "invalid", str(exc)

    except UnicodeDecodeError as exc:
        return "invalid", str(exc)


def _run_bandit_on_file(
    file_path: str | Path,
    output_json: str | Path,
    severity_level: str = "medium",
    confidence_level: str = "medium",
) -> dict:
    """
    Run Bandit on a single Python file and save raw JSON output.

    Bandit return code 1 means findings were found, not that the scan failed.
    """
    source_path = Path(file_path)
    output_path = Path(output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not source_path.exists():
        raise FileNotFoundError(f"Python file not found for Bandit scan: {source_path}")

    command = [
        "bandit",
        str(source_path),
        "-f",
        "json",
        "-o",
        str(output_path),
        "--severity-level",
        severity_level,
        "--confidence-level",
        confidence_level,
    ]

    started_at = datetime.now(timezone.utc)

    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        shell=False,
    )

    finished_at = datetime.now(timezone.utc)

    if completed.returncode not in {0, 1}:
        raise RuntimeError(
            "Bandit verification scan failed.\n"
            f"Command: {' '.join(command)}\n"
            f"Return code: {completed.returncode}\n"
            f"STDOUT: {completed.stdout}\n"
            f"STDERR: {completed.stderr}"
        )

    return {
        "tool": "bandit",
        "file_path": str(source_path),
        "output_json": str(output_path),
        "severity_level": severity_level,
        "confidence_level": confidence_level,
        "return_code": completed.returncode,
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def _load_bandit_results(raw_json_path: str | Path) -> list[dict]:
    """
    Load Bandit results from a raw JSON file.
    """
    path = Path(raw_json_path)

    if not path.exists():
        raise FileNotFoundError(f"Bandit JSON file not found: {path}")

    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("results", [])


def _rule_ids(findings: list[dict]) -> set[str]:
    """
    Extract Bandit rule IDs from findings.
    """
    return {str(finding.get("test_id", "")) for finding in findings if finding.get("test_id")}


def _medium_high_new_findings(
    original_findings: list[dict],
    patched_findings: list[dict],
) -> list[dict]:
    """
    Identify new medium/high Bandit rule IDs that appear after patching.

    This is a rule-level comparison. It does not prove complete security.
    It is used as a practical scanner-based regression check.
    """
    original_rules = _rule_ids(original_findings)
    new_findings: list[dict] = []

    for finding in patched_findings:
        rule_id = str(finding.get("test_id", ""))
        severity = str(finding.get("issue_severity", "")).upper()

        if severity in {"MEDIUM", "HIGH"} and rule_id not in original_rules:
            new_findings.append(finding)

    return new_findings


def _classify_patch(
    target_rule_id: str,
    original_findings: list[dict],
    patched_findings: list[dict],
    parse_status: str,
) -> tuple[str, bool, list[dict], str]:
    """
    Classify one patch attempt.

    Decision states:
    - Verified
    - Target remains
    - Regression
    - Invalid patch
    - Needs review
    """
    if parse_status != "valid":
        return "Invalid patch", False, [], "Patched file does not parse."

    patched_rules = _rule_ids(patched_findings)
    target_removed = target_rule_id not in patched_rules

    new_medium_high = _medium_high_new_findings(
        original_findings=original_findings,
        patched_findings=patched_findings,
    )

    if new_medium_high:
        return (
            "Regression",
            target_removed,
            new_medium_high,
            "New medium/high Bandit finding appeared after patching.",
        )

    if target_removed:
        return (
            "Verified",
            True,
            [],
            "Target rule was removed and no new medium/high Bandit finding appeared.",
        )

    if not target_removed:
        return (
            "Target remains",
            False,
            [],
            "Target rule still appears after patching.",
        )

    return "Needs review", target_removed, [], "Verification result was unclear."


def verify_patch_attempts(
    patch_attempts: list[dict],
    verification_dir: str | Path,
    severity_level: str = "medium",
    confidence_level: str = "medium",
) -> list[dict]:
    """
    Verify patch attempts by parse-checking and re-scanning patched code.

    For each patch:
    1. Check patched.py parses.
    2. Scan original.py with Bandit.
    3. Scan patched.py with Bandit.
    4. Compare target rule and new medium/high findings.
    5. Assign final decision.
    """
    verification_path = Path(verification_dir)
    verification_path.mkdir(parents=True, exist_ok=True)

    verification_results: list[dict] = []

    for attempt in patch_attempts:
        patch_id = attempt.get("patch_id", "")
        patch_status = attempt.get("patch_status", "")
        target_rule_id = attempt.get("rule_id", "")

        patch_verification_dir = verification_path / patch_id
        patch_verification_dir.mkdir(parents=True, exist_ok=True)

        original_file = attempt.get("original_copy", "")
        patched_file = attempt.get("patched_file", "")

        if patch_status != "generated":
            verification_results.append(
                {
                    "patch_id": patch_id,
                    "finding_id": attempt.get("finding_id", ""),
                    "sample_id": attempt.get("sample_id", ""),
                    "rule_id": target_rule_id,
                    "severity": attempt.get("severity", ""),
                    "cwe": attempt.get("cwe", ""),
                    "patched_file": patched_file,
                    "parse_status": "invalid",
                    "parse_error": "Patch was not generated.",
                    "original_findings_count": 0,
                    "patched_findings_count": 0,
                    "target_removed": "false",
                    "new_medium_high_count": 0,
                    "decision": "Invalid patch",
                    "decision_reason": "Patch attempt status was not generated.",
                    "original_scan_json": "",
                    "patched_scan_json": "",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            )
            continue

        parse_status, parse_error = _parse_check_file(patched_file)

        original_scan_json = patch_verification_dir / "original_bandit.json"
        patched_scan_json = patch_verification_dir / "patched_bandit.json"

        if parse_status != "valid":
            verification_results.append(
                {
                    "patch_id": patch_id,
                    "finding_id": attempt.get("finding_id", ""),
                    "sample_id": attempt.get("sample_id", ""),
                    "rule_id": target_rule_id,
                    "severity": attempt.get("severity", ""),
                    "cwe": attempt.get("cwe", ""),
                    "patched_file": patched_file,
                    "parse_status": parse_status,
                    "parse_error": parse_error,
                    "original_findings_count": 0,
                    "patched_findings_count": 0,
                    "target_removed": "false",
                    "new_medium_high_count": 0,
                    "decision": "Invalid patch",
                    "decision_reason": "Patched file failed Python parse check.",
                    "original_scan_json": "",
                    "patched_scan_json": "",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            )
            continue

        _run_bandit_on_file(
            file_path=original_file,
            output_json=original_scan_json,
            severity_level=severity_level,
            confidence_level=confidence_level,
        )

        _run_bandit_on_file(
            file_path=patched_file,
            output_json=patched_scan_json,
            severity_level=severity_level,
            confidence_level=confidence_level,
        )

        original_findings = _load_bandit_results(original_scan_json)
        patched_findings = _load_bandit_results(patched_scan_json)

        decision, target_removed, new_medium_high, decision_reason = _classify_patch(
            target_rule_id=target_rule_id,
            original_findings=original_findings,
            patched_findings=patched_findings,
            parse_status=parse_status,
        )

        verification_results.append(
            {
                "patch_id": patch_id,
                "finding_id": attempt.get("finding_id", ""),
                "sample_id": attempt.get("sample_id", ""),
                "rule_id": target_rule_id,
                "severity": attempt.get("severity", ""),
                "cwe": attempt.get("cwe", ""),
                "patched_file": patched_file,
                "parse_status": parse_status,
                "parse_error": parse_error,
                "original_findings_count": len(original_findings),
                "patched_findings_count": len(patched_findings),
                "target_removed": str(target_removed).lower(),
                "new_medium_high_count": len(new_medium_high),
                "decision": decision,
                "decision_reason": decision_reason,
                "original_scan_json": str(original_scan_json),
                "patched_scan_json": str(patched_scan_json),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    return verification_results


def write_verification_results_csv(
    verification_results: list[dict],
    output_csv: str | Path,
) -> None:
    """
    Write verification results to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not verification_results:
        output_path.write_text("", encoding="utf-8")
        return

    fieldnames = list(verification_results[0].keys())

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(verification_results)


def write_verification_results_jsonl(
    verification_results: list[dict],
    output_jsonl: str | Path,
) -> None:
    """
    Write verification results to JSONL.
    """
    output_path = Path(output_jsonl)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for result in verification_results:
            file.write(json.dumps(result) + "\n")


def summarize_verification_results(
    verification_results: list[dict],
) -> dict[str, int]:
    """
    Summarize verification decisions.
    """
    summary = {
        "total_verified_attempts": len(verification_results),
        "Verified": 0,
        "Target remains": 0,
        "Regression": 0,
        "Invalid patch": 0,
        "Needs review": 0,
    }

    for result in verification_results:
        decision = result.get("decision", "")

        if decision in summary:
            summary[decision] += 1
        else:
            summary["Needs review"] += 1

    return summary