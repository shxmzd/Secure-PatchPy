"""
Parse-check real pilot generated Python files.

Reads:
    data/generated/real_pilot/*.py

Writes:
    results/runs/real_pilot_parse_results.csv
"""

from __future__ import annotations

import ast
import csv
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_DIR = Path("data/generated/real_pilot")
DEFAULT_OUTPUT_PATH = Path("results/runs/real_pilot_parse_results.csv")


def count_lines(text: str) -> int:
    if not text:
        return 0
    return len(text.splitlines())


def parse_check_file(path: Path) -> dict[str, object]:
    code = path.read_text(encoding="utf-8", errors="replace")

    try:
        ast.parse(code)
        parse_valid = True
        parse_error = ""
    except SyntaxError as exc:
        parse_valid = False
        parse_error = f"{exc.__class__.__name__}: {exc}"

    return {
        "file": str(path),
        "filename": path.name,
        "parse_valid": parse_valid,
        "parse_error": parse_error,
        "size_bytes": path.stat().st_size,
        "line_count": count_lines(code),
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def parse_check_real_pilot(
    input_dir: Path = DEFAULT_INPUT_DIR,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, int]:
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    files = sorted(input_dir.glob("*.py"))

    results = [parse_check_file(path) for path in files]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "file",
        "filename",
        "parse_valid",
        "parse_error",
        "size_bytes",
        "line_count",
        "checked_at",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    total_files = len(results)
    valid = sum(1 for row in results if row["parse_valid"] is True)
    invalid = total_files - valid

    return {
        "total_files": total_files,
        "valid": valid,
        "invalid": invalid,
    }