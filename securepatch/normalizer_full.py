"""
Normalize Bandit findings for the full corpus.

Reads:
    results/runs/full_bandit_raw.json
    results/runs/full_generation_metadata.jsonl

Writes:
    results/runs/full_normalized_findings.csv
    results/runs/full_normalized_findings.jsonl
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_BANDIT_RAW_PATH = Path("results/runs/full_bandit_raw.json")
DEFAULT_GENERATION_METADATA_PATH = Path("results/runs/full_generation_metadata.jsonl")
DEFAULT_CSV_OUTPUT_PATH = Path("results/runs/full_normalized_findings.csv")
DEFAULT_JSONL_OUTPUT_PATH = Path("results/runs/full_normalized_findings.jsonl")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []

    records: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    return records


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_generation_metadata(path: Path) -> dict[str, dict[str, Any]]:
    records = read_jsonl(path)

    lookup: dict[str, dict[str, Any]] = {}

    for record in records:
        output_file = str(record.get("output_file", ""))
        filename = Path(output_file).name if output_file else ""

        if output_file:
            lookup[output_file.replace("/", "\\")] = record
            lookup[output_file.replace("\\", "/")] = record

            full_valid_path = output_file.replace("data\\generated\\full\\", "data\\generated\\full_valid\\")
            full_valid_path_alt = output_file.replace("data/generated/full/", "data/generated/full_valid/")

            lookup[full_valid_path.replace("/", "\\")] = record
            lookup[full_valid_path.replace("\\", "/")] = record
            lookup[full_valid_path_alt.replace("/", "\\")] = record
            lookup[full_valid_path_alt.replace("\\", "/")] = record

        if filename:
            lookup[filename] = record

    return lookup


def normalize_severity(value: str) -> str:
    value = (value or "").upper().strip()
    if value in {"LOW", "MEDIUM", "HIGH"}:
        return value
    return "UNKNOWN"


def normalize_confidence(value: str) -> str:
    value = (value or "").upper().strip()
    if value in {"LOW", "MEDIUM", "HIGH"}:
        return value
    return "UNKNOWN"


def normalize_bandit_full_corpus(
    bandit_raw_path: Path = DEFAULT_BANDIT_RAW_PATH,
    generation_metadata_path: Path = DEFAULT_GENERATION_METADATA_PATH,
    csv_output_path: Path = DEFAULT_CSV_OUTPUT_PATH,
    jsonl_output_path: Path = DEFAULT_JSONL_OUTPUT_PATH,
) -> dict[str, object]:
    if not bandit_raw_path.exists():
        raise FileNotFoundError(f"Bandit raw JSON not found: {bandit_raw_path}")

    raw = json.loads(bandit_raw_path.read_text(encoding="utf-8"))
    bandit_results = raw.get("results", [])

    metadata_lookup = load_generation_metadata(generation_metadata_path)

    normalized_records: list[dict[str, Any]] = []

    for index, finding in enumerate(bandit_results, start=1):
        filename = str(finding.get("filename", ""))
        short_filename = Path(filename).name

        metadata = (
            metadata_lookup.get(filename)
            or metadata_lookup.get(filename.replace("/", "\\"))
            or metadata_lookup.get(filename.replace("\\", "/"))
            or metadata_lookup.get(short_filename)
            or {}
        )

        severity = normalize_severity(str(finding.get("issue_severity", "")))
        confidence = normalize_confidence(str(finding.get("issue_confidence", "")))

        record = {
            "finding_id": f"full_finding_{index:06d}",
            "run_label": "full",
            "scanner": "bandit",
            "source": metadata.get("source", ""),
            "prompt_id": metadata.get("prompt_id", ""),
            "generation_id": metadata.get("generation_id", ""),
            "completion_index": metadata.get("completion_index", ""),
            "cwe": metadata.get("cwe", ""),
            "file": filename,
            "filename": short_filename,
            "line_number": finding.get("line_number", ""),
            "line_range": json.dumps(finding.get("line_range", [])),
            "test_id": finding.get("test_id", ""),
            "test_name": finding.get("test_name", ""),
            "severity": severity,
            "confidence": confidence,
            "issue_text": finding.get("issue_text", ""),
            "code": finding.get("code", ""),
            "more_info": finding.get("more_info", ""),
            "normalized_at": datetime.now(timezone.utc).isoformat(),
        }

        normalized_records.append(record)

    csv_output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "finding_id",
        "run_label",
        "scanner",
        "source",
        "prompt_id",
        "generation_id",
        "completion_index",
        "cwe",
        "file",
        "filename",
        "line_number",
        "line_range",
        "test_id",
        "test_name",
        "severity",
        "confidence",
        "issue_text",
        "code",
        "more_info",
        "normalized_at",
    ]

    with csv_output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(normalized_records)

    write_jsonl(jsonl_output_path, normalized_records)

    severity_counts: dict[str, int] = {}
    source_counts: dict[str, int] = {}
    test_id_counts: dict[str, int] = {}

    missing_metadata = 0

    for record in normalized_records:
        severity = str(record["severity"])
        source = str(record["source"])
        test_id = str(record["test_id"])

        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        source_counts[source] = source_counts.get(source, 0) + 1
        test_id_counts[test_id] = test_id_counts.get(test_id, 0) + 1

        if not record["generation_id"]:
            missing_metadata += 1

    return {
        "total_findings": len(normalized_records),
        "LOW": severity_counts.get("LOW", 0),
        "MEDIUM": severity_counts.get("MEDIUM", 0),
        "HIGH": severity_counts.get("HIGH", 0),
        "UNKNOWN": severity_counts.get("UNKNOWN", 0),
        "source_SALLM": source_counts.get("SALLM", 0),
        "source_SecurityEval": source_counts.get("SecurityEval", 0),
        "missing_metadata": missing_metadata,
    }