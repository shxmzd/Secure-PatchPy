"""
Exact deduplication for real pilot generated Python files.

Reads:
    data/generated/real_pilot/*.py

Writes:
    results/runs/real_pilot_duplicate_report.csv
"""

from __future__ import annotations

import csv
import hashlib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_INPUT_DIR = Path("data/generated/real_pilot")
DEFAULT_OUTPUT_PATH = Path("results/runs/real_pilot_duplicate_report.csv")


def file_sha256(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest()


def deduplicate_real_pilot(
    input_dir: Path = DEFAULT_INPUT_DIR,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, object]:
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    files = sorted(input_dir.glob("*.py"))

    hash_to_files: dict[str, list[Path]] = defaultdict(list)

    for path in files:
        hash_to_files[file_sha256(path)].append(path)

    duplicate_groups = {
        digest: paths
        for digest, paths in hash_to_files.items()
        if len(paths) > 1
    }

    rows: list[dict[str, object]] = []

    group_number = 0
    duplicate_file_count = 0

    for digest, paths in sorted(duplicate_groups.items()):
        group_number += 1
        canonical = paths[0]

        for index, path in enumerate(paths):
            is_canonical = index == 0
            if not is_canonical:
                duplicate_file_count += 1

            rows.append(
                {
                    "duplicate_group": group_number,
                    "file": str(path),
                    "filename": path.name,
                    "sha256": digest,
                    "is_canonical": is_canonical,
                    "canonical_file": str(canonical),
                    "size_bytes": path.stat().st_size,
                    "checked_at": datetime.now(timezone.utc).isoformat(),
                }
            )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "duplicate_group",
        "file",
        "filename",
        "sha256",
        "is_canonical",
        "canonical_file",
        "size_bytes",
        "checked_at",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    total_files = len(files)
    unique_files = len(hash_to_files)
    duplicate_groups_count = len(duplicate_groups)
    duplicate_rate_percent = (
        round((duplicate_file_count / total_files) * 100, 2)
        if total_files
        else 0.0
    )

    return {
        "total_files": total_files,
        "unique_files": unique_files,
        "duplicate_files": duplicate_file_count,
        "duplicate_groups": duplicate_groups_count,
        "duplicate_rate_percent": duplicate_rate_percent,
    }