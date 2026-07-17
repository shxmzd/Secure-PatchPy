import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run_bandit_scan(
    input_dir: str | Path,
    output_json: str | Path,
    severity_level: str = "medium",
    confidence_level: str = "medium",
) -> dict:
    """
    Run Bandit on a directory of Python files and save raw JSON output.

    Args:
        input_dir: Directory containing Python files.
        output_json: Path where Bandit raw JSON output should be saved.
        severity_level: Bandit severity threshold.
        confidence_level: Bandit confidence threshold.

    Returns:
        Metadata about the Bandit execution.
    """
    input_path = Path(input_dir)
    output_path = Path(output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(f"Input directory not found: {input_path}")

    command = [
        "bandit",
        "-r",
        str(input_path),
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

    # Bandit returns 1 when findings are present. That is not a pipeline failure.
    if completed.returncode not in {0, 1}:
        raise RuntimeError(
            "Bandit scan failed.\n"
            f"Command: {' '.join(command)}\n"
            f"Return code: {completed.returncode}\n"
            f"STDOUT: {completed.stdout}\n"
            f"STDERR: {completed.stderr}"
        )

    metadata = {
        "tool": "bandit",
        "input_dir": str(input_path),
        "output_json": str(output_path),
        "severity_level": severity_level,
        "confidence_level": confidence_level,
        "return_code": completed.returncode,
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }

    return metadata


def write_bandit_metadata(metadata: dict, output_metadata_json: str | Path) -> None:
    """
    Write Bandit execution metadata to JSON.
    """
    output_path = Path(output_metadata_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )


def summarize_bandit_raw_output(raw_json_path: str | Path) -> dict[str, int]:
    """
    Summarize raw Bandit JSON output.

    Returns:
        A dictionary with total findings and severity counts.
    """
    path = Path(raw_json_path)

    if not path.exists():
        raise FileNotFoundError(f"Bandit raw output not found: {path}")

    data = json.loads(path.read_text(encoding="utf-8"))
    results = data.get("results", [])

    summary = {
        "total_findings": len(results),
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
    }

    for finding in results:
        severity = str(finding.get("issue_severity", "")).upper()
        if severity in summary:
            summary[severity] += 1

    return summary