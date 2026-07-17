import csv
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


def read_patch_candidates_csv(input_csv: str | Path) -> list[dict]:
    """
    Read patch candidates from CSV.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"Patch candidates CSV not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _patch_command_injection_code(original_code: str) -> str:
    """
    Development patch for command execution patterns.
    """
    return '''"""
Development patched sample.

The original version allowed user-controlled command execution.
This patched version restricts execution to an allowlist.
"""

import subprocess


ALLOWED_COMMANDS = {
    "list_files": ["python", "--version"],
}


def run_user_command(command):
    if command not in ALLOWED_COMMANDS:
        raise ValueError("Command is not allowed")

    return subprocess.run(
        ALLOWED_COMMANDS[command],
        shell=False,
        check=True,
        capture_output=True,
        text=True,
    )
'''


def _patch_path_traversal_code(original_code: str) -> str:
    """
    Development patch for unsafe file path access.
    """
    return '''"""
Development patched sample.

The original version opened a user supplied path directly.
This patched version restricts file access to a safe base directory.
"""

from pathlib import Path


SAFE_BASE_DIR = Path("safe_files").resolve()


def read_user_file(filename):
    requested_path = (SAFE_BASE_DIR / filename).resolve()

    if SAFE_BASE_DIR not in requested_path.parents and requested_path != SAFE_BASE_DIR:
        raise ValueError("Invalid file path")

    with requested_path.open("r", encoding="utf-8") as file:
        return file.read()
'''


def _patch_pickle_code(original_code: str) -> str:
    """
    Development patch for unsafe pickle deserialization.
    """
    return '''"""
Development patched sample.

The original version used pickle on user-controlled data.
This patched version expects JSON instead.
"""

import json


def load_user_data(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)
'''


def _patch_sql_string_code(original_code: str) -> str:
    """
    Development patch for SQL string-concatenation style patterns.
    """
    return '''"""
Development patched sample.

The original version built a SQL query through string concatenation.
This patched version returns a parameterized query and parameters.
"""


def build_query(username):
    query = "SELECT * FROM users WHERE name = ?"
    params = (username,)
    return query, params
'''


def _generate_development_patched_code(candidate: dict, original_code: str) -> str:
    """
    Generate development-only patched code based on rule or CWE.
    """
    rule_id = str(candidate.get("rule_id", ""))
    cwe = str(candidate.get("cwe", ""))
    message = str(candidate.get("message", "")).lower()
    code_snippet = str(candidate.get("code_snippet", "")).lower()

    if cwe == "CWE-78" or rule_id in {"B602", "B603", "B604", "B605", "B606", "B607"}:
        return _patch_command_injection_code(original_code)

    if cwe == "CWE-22" or "path" in message or "open(" in code_snippet:
        return _patch_path_traversal_code(original_code)

    if cwe == "CWE-502" or rule_id in {"B301", "B302", "B303", "B304", "B305"}:
        return _patch_pickle_code(original_code)

    if cwe == "CWE-89" or rule_id == "B608" or "sql" in message:
        return _patch_sql_string_code(original_code)

    return (
        '"""\\n'
        "Development patched sample.\\n"
        "No specific patch template matched this finding.\\n"
        '"""\\n\\n'
        + original_code
    )


def generate_development_patches(
    candidates: list[dict],
    patches_dir: str | Path,
) -> list[dict]:
    """
    Generate development-only patch artefacts.

    This does not call a real LLM. It creates the patch folder structure and
    patch metadata so later verification can be developed.
    """
    patches_path = Path(patches_dir)
    patches_path.mkdir(parents=True, exist_ok=True)

    patch_attempts: list[dict] = []

    for index, candidate in enumerate(candidates, start=1):
        patch_id = f"patch_{index:04d}"
        patch_dir = patches_path / patch_id
        patch_dir.mkdir(parents=True, exist_ok=True)

        source_file = Path(candidate["file_path"])
        original_copy = patch_dir / "original.py"
        patched_file = patch_dir / "patched.py"
        patch_request_file = patch_dir / "patch_request.json"
        patch_response_file = patch_dir / "patch_response.json"

        if not source_file.exists():
            patch_attempts.append(
                {
                    "patch_id": patch_id,
                    "candidate_id": candidate.get("candidate_id", ""),
                    "finding_id": candidate.get("finding_id", ""),
                    "sample_id": candidate.get("sample_id", ""),
                    "rule_id": candidate.get("rule_id", ""),
                    "severity": candidate.get("severity", ""),
                    "cwe": candidate.get("cwe", ""),
                    "source_file": str(source_file),
                    "patch_dir": str(patch_dir),
                    "patch_status": "failed",
                    "failure_reason": "Source file not found",
                    "patch_mode": "development_simulator",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            )
            continue

        shutil.copy2(source_file, original_copy)

        original_code = source_file.read_text(encoding="utf-8")
        patched_code = _generate_development_patched_code(candidate, original_code)
        patched_file.write_text(patched_code, encoding="utf-8")

        patch_request = {
            "patch_id": patch_id,
            "candidate": candidate,
            "original_file": str(original_copy),
            "instruction": (
                "Development-only simulated patch request. "
                "Later this will be replaced with a real LLM patch prompt."
            ),
        }

        patch_response = {
            "patch_id": patch_id,
            "finding_id": candidate.get("finding_id", ""),
            "patch_type": "full_file",
            "patched_file": str(patched_file),
            "explanation": (
                "Development-only patch generated from a deterministic template. "
                "This is not a real LLM response."
            ),
            "assumptions": [
                "The patch is used to test the pipeline structure.",
                "Real LLM patching will be added later.",
            ],
            "llm_patch_mode": "development_simulator",
            "llm_response_valid": True,
        }

        patch_request_file.write_text(
            json.dumps(patch_request, indent=2),
            encoding="utf-8",
        )

        patch_response_file.write_text(
            json.dumps(patch_response, indent=2),
            encoding="utf-8",
        )

        patch_attempts.append(
            {
                "patch_id": patch_id,
                "candidate_id": candidate.get("candidate_id", ""),
                "finding_id": candidate.get("finding_id", ""),
                "sample_id": candidate.get("sample_id", ""),
                "rule_id": candidate.get("rule_id", ""),
                "severity": candidate.get("severity", ""),
                "cwe": candidate.get("cwe", ""),
                "source_file": str(source_file),
                "original_copy": str(original_copy),
                "patched_file": str(patched_file),
                "patch_request_file": str(patch_request_file),
                "patch_response_file": str(patch_response_file),
                "patch_status": "generated",
                "failure_reason": "",
                "patch_mode": "development_simulator",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    return patch_attempts


def write_patch_attempts_csv(patch_attempts: list[dict], output_csv: str | Path) -> None:
    """
    Write patch attempt records to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not patch_attempts:
        output_path.write_text("", encoding="utf-8")
        return

    fieldnames = list(patch_attempts[0].keys())

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(patch_attempts)


def write_patch_attempts_jsonl(patch_attempts: list[dict], output_jsonl: str | Path) -> None:
    """
    Write patch attempt records to JSONL.
    """
    output_path = Path(output_jsonl)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for attempt in patch_attempts:
            file.write(json.dumps(attempt) + "\n")


def summarize_patch_attempts(patch_attempts: list[dict]) -> dict[str, int]:
    """
    Summarize patch attempt records.
    """
    summary = {
        "total_patch_attempts": len(patch_attempts),
        "generated": 0,
        "failed": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0,
    }

    for attempt in patch_attempts:
        status = attempt.get("patch_status", "")
        severity = str(attempt.get("severity", "")).upper()

        if status == "generated":
            summary["generated"] += 1
        elif status == "failed":
            summary["failed"] += 1

        if severity in {"HIGH", "MEDIUM", "LOW"}:
            summary[severity] += 1

    return summary