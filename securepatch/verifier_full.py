"""
Verify Ollama-generated full-subset patches.

Reads:
    results/runs/full_patch_attempts.csv

Writes:
    results/runs/full_verification_results.csv
    results/runs/full_verification_results.jsonl
    results/runs/full_verification/patch_0001/*
"""

from __future__ import annotations

import ast
import csv
import json
import shutil
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_PATCH_ATTEMPTS_PATH = Path("results/runs/full_patch_attempts.csv")
DEFAULT_OUTPUT_CSV_PATH = Path("results/runs/full_verification_results.csv")
DEFAULT_OUTPUT_JSONL_PATH = Path("results/runs/full_verification_results.jsonl")
DEFAULT_VERIFICATION_ROOT = Path("results/runs/full_verification")


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def parse_check_file(path: Path) -> tuple[bool, str]:
    try:
        code = path.read_text(encoding="utf-8", errors="replace")
        ast.parse(code)
        return True, ""
    except SyntaxError as exc:
        return False, f"{exc.__class__.__name__}: {exc}"


def run_bandit_json(path: Path, output_path: Path) -> dict[str, Any]:
    bandit_exe = shutil.which("bandit")
    if bandit_exe is None:
        raise RuntimeError("Bandit was not found. Make sure the virtual environment is activated.")

    command = [
        bandit_exe,
        str(path),
        "-f",
        "json",
        "-o",
        str(output_path),
    ]

    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
    )

    if not output_path.exists():
        raise RuntimeError(
            "Bandit did not create JSON output. "
            f"Return code: {completed.returncode}. STDERR: {completed.stderr}"
        )

    raw = json.loads(output_path.read_text(encoding="utf-8"))

    return {
        "command": command,
        "return_code": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "raw": raw,
    }


def has_target_finding(results: list[dict[str, Any]], test_id: str) -> bool:
    for finding in results:
        if str(finding.get("test_id", "")) == test_id:
            return True
    return False


def count_medium_high(results: list[dict[str, Any]]) -> int:
    count = 0

    for finding in results:
        severity = str(finding.get("issue_severity", "")).upper().strip()
        if severity in {"MEDIUM", "HIGH"}:
            count += 1

    return count


def severity_counts(results: list[dict[str, Any]]) -> dict[str, int]:
    counter = Counter(
        str(finding.get("issue_severity", "UNKNOWN")).upper().strip()
        for finding in results
    )
    return dict(counter)


def verify_full_patches(
    patch_attempts_path: Path = DEFAULT_PATCH_ATTEMPTS_PATH,
    output_csv_path: Path = DEFAULT_OUTPUT_CSV_PATH,
    output_jsonl_path: Path = DEFAULT_OUTPUT_JSONL_PATH,
    verification_root: Path = DEFAULT_VERIFICATION_ROOT,
) -> dict[str, int]:
    if not patch_attempts_path.exists():
        raise FileNotFoundError(f"Patch attempts CSV not found: {patch_attempts_path}")

    with patch_attempts_path.open("r", encoding="utf-8", newline="") as csv_file:
        attempts = list(csv.DictReader(csv_file))

    verification_root.mkdir(parents=True, exist_ok=True)
    output_csv_path.parent.mkdir(parents=True, exist_ok=True)

    verification_records: list[dict[str, Any]] = []

    verified = 0
    target_remains = 0
    regression = 0
    invalid_patch = 0
    needs_review = 0

    for attempt in attempts:
        patch_id = attempt.get("patch_id", "")
        test_id = attempt.get("test_id", "")
        original_file = Path(attempt.get("original_copy", ""))
        patched_file = Path(attempt.get("patched_file", ""))

        verification_dir = verification_root / patch_id
        verification_dir.mkdir(parents=True, exist_ok=True)

        original_bandit_path = verification_dir / "original_bandit.json"
        patched_bandit_path = verification_dir / "patched_bandit.json"

        decision = "Needs review"
        reason = ""

        try:
            patched_parse_valid, patched_parse_error = parse_check_file(patched_file)

            if not patched_parse_valid:
                decision = "Invalid patch"
                reason = patched_parse_error
                invalid_patch += 1

                original_results = []
                patched_results = []
                original_counts = {}
                patched_counts = {}

            else:
                original_scan = run_bandit_json(original_file, original_bandit_path)
                patched_scan = run_bandit_json(patched_file, patched_bandit_path)

                original_results = original_scan["raw"].get("results", [])
                patched_results = patched_scan["raw"].get("results", [])

                original_counts = severity_counts(original_results)
                patched_counts = severity_counts(patched_results)

                target_still_present = has_target_finding(patched_results, test_id)

                original_medium_high = count_medium_high(original_results)
                patched_medium_high = count_medium_high(patched_results)

                if target_still_present:
                    decision = "Target remains"
                    reason = f"Bandit test_id {test_id} still appears in patched file."
                    target_remains += 1
                elif patched_medium_high > original_medium_high:
                    decision = "Regression"
                    reason = "Patched file has more Medium/High findings than original."
                    regression += 1
                else:
                    decision = "Verified"
                    reason = "Target finding removed and no Medium/High regression detected."
                    verified += 1

        except Exception as exc:
            decision = "Needs review"
            reason = f"{exc.__class__.__name__}: {exc}"
            needs_review += 1
            patched_parse_valid = False
            patched_parse_error = reason
            original_results = []
            patched_results = []
            original_counts = {}
            patched_counts = {}

        verification_records.append(
            {
                "patch_id": patch_id,
                "candidate_id": attempt.get("candidate_id", ""),
                "finding_id": attempt.get("finding_id", ""),
                "subset_id": attempt.get("subset_id", ""),
                "source": attempt.get("source", ""),
                "prompt_id": attempt.get("prompt_id", ""),
                "generation_id": attempt.get("generation_id", ""),
                "cwe": attempt.get("cwe", ""),
                "test_id": test_id,
                "severity": attempt.get("severity", ""),
                "llm_priority": attempt.get("llm_priority", ""),
                "original_file": str(original_file),
                "patched_file": str(patched_file),
                "patched_parse_valid": patched_parse_valid,
                "patched_parse_error": patched_parse_error,
                "original_total_findings": len(original_results),
                "patched_total_findings": len(patched_results),
                "original_medium_high_findings": count_medium_high(original_results),
                "patched_medium_high_findings": count_medium_high(patched_results),
                "original_severity_counts": json.dumps(original_counts, sort_keys=True),
                "patched_severity_counts": json.dumps(patched_counts, sort_keys=True),
                "decision": decision,
                "reason": reason,
                "verification_dir": str(verification_dir),
                "verified_at": datetime.now(timezone.utc).isoformat(),
            }
        )

    fieldnames = [
        "patch_id",
        "candidate_id",
        "finding_id",
        "subset_id",
        "source",
        "prompt_id",
        "generation_id",
        "cwe",
        "test_id",
        "severity",
        "llm_priority",
        "original_file",
        "patched_file",
        "patched_parse_valid",
        "patched_parse_error",
        "original_total_findings",
        "patched_total_findings",
        "original_medium_high_findings",
        "patched_medium_high_findings",
        "original_severity_counts",
        "patched_severity_counts",
        "decision",
        "reason",
        "verification_dir",
        "verified_at",
    ]

    with output_csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(verification_records)

    write_jsonl(output_jsonl_path, verification_records)

    return {
        "total_verified_attempts": len(attempts),
        "Verified": verified,
        "Target remains": target_remains,
        "Regression": regression,
        "Invalid patch": invalid_patch,
        "Needs review": needs_review,
    }