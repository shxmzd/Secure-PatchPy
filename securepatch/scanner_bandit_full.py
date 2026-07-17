"""
Bandit scanner for the full valid generated corpus.

Reads:
    data/generated/full_valid/*.py

Writes:
    results/runs/full_bandit_raw.json
    results/runs/full_bandit_scan_metadata.json
"""

from __future__ import annotations

import json
import shutil
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_DIR = Path("data/generated/full_valid")
DEFAULT_RAW_OUTPUT_PATH = Path("results/runs/full_bandit_raw.json")
DEFAULT_METADATA_PATH = Path("results/runs/full_bandit_scan_metadata.json")


def scan_bandit_full_corpus(
    input_dir: Path = DEFAULT_INPUT_DIR,
    raw_output_path: Path = DEFAULT_RAW_OUTPUT_PATH,
    metadata_path: Path = DEFAULT_METADATA_PATH,
) -> dict[str, object]:
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    bandit_exe = shutil.which("bandit")
    if bandit_exe is None:
        raise RuntimeError("Bandit was not found. Make sure the virtual environment is activated.")

    raw_output_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        bandit_exe,
        "-r",
        str(input_dir),
        "-f",
        "json",
        "-o",
        str(raw_output_path),
    ]

    started_at = datetime.now(timezone.utc).isoformat()

    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
    )

    finished_at = datetime.now(timezone.utc).isoformat()

    if not raw_output_path.exists():
        raise RuntimeError(
            "Bandit did not create the expected JSON output file. "
            f"Return code: {completed.returncode}. "
            f"STDERR: {completed.stderr}"
        )

    raw = json.loads(raw_output_path.read_text(encoding="utf-8"))

    results = raw.get("results", [])

    severity_counts = Counter(
        finding.get("issue_severity", "UNKNOWN")
        for finding in results
    )

    confidence_counts = Counter(
        finding.get("issue_confidence", "UNKNOWN")
        for finding in results
    )

    test_id_counts = Counter(
        finding.get("test_id", "UNKNOWN")
        for finding in results
    )

    files_scanned = sorted(str(path) for path in input_dir.glob("*.py"))

    metadata = {
        "input_dir": str(input_dir),
        "raw_output_path": str(raw_output_path),
        "command": command,
        "return_code": completed.returncode,
        "started_at": started_at,
        "finished_at": finished_at,
        "files_scanned_count": len(files_scanned),
        "total_findings": len(results),
        "severity_counts": dict(severity_counts),
        "confidence_counts": dict(confidence_counts),
        "test_id_counts": dict(test_id_counts),
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }

    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return {
        "files_scanned": len(files_scanned),
        "total_findings": len(results),
        "LOW": severity_counts.get("LOW", 0),
        "MEDIUM": severity_counts.get("MEDIUM", 0),
        "HIGH": severity_counts.get("HIGH", 0),
        "return_code": completed.returncode,
    }
