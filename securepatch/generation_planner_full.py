"""
Full generation planner for SecurePatch-Py.

Reads:
    data/prompts/combined/combined_prompts.jsonl

Writes:
    results/runs/full_generation_plan.jsonl
    results/runs/full_generation_plan.csv

Expected with current local datasets:
    221 prompts x 11 completions = 2,431 planned generations
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_INPUT_PATH = Path("data/prompts/combined/combined_prompts.jsonl")
DEFAULT_PLAN_JSONL_PATH = Path("results/runs/full_generation_plan.jsonl")
DEFAULT_PLAN_CSV_PATH = Path("results/runs/full_generation_plan.csv")
DEFAULT_OUTPUT_DIR = Path("data/generated/full")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Combined prompts file not found: {path}")

    records: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at {path}, line {line_number}") from exc

    return records


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def get_prompt_text(record: dict[str, Any]) -> str:
    return (
        record.get("prompt_text")
        or record.get("prompt")
        or record.get("Prompt")
        or record.get("task")
        or record.get("instruction")
        or ""
    )


def safe_prompt_id(record: dict[str, Any], index: int) -> str:
    prompt_id = (
        record.get("prompt_id")
        or record.get("id")
        or record.get("ID")
        or f"prompt_{index:04d}"
    )

    prompt_id = str(prompt_id).strip()
    prompt_id = prompt_id.replace("\\", "_").replace("/", "_").replace(" ", "_")
    prompt_id = prompt_id.replace(":", "_").replace(".", "_")

    return prompt_id


def create_full_generation_plan(
    input_path: Path = DEFAULT_INPUT_PATH,
    plan_jsonl_path: Path = DEFAULT_PLAN_JSONL_PATH,
    plan_csv_path: Path = DEFAULT_PLAN_CSV_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    completions_per_prompt: int = 11,
) -> dict[str, int]:
    records = read_jsonl(input_path)

    output_dir.mkdir(parents=True, exist_ok=True)
    plan_jsonl_path.parent.mkdir(parents=True, exist_ok=True)

    plan_records: list[dict[str, Any]] = []

    source_counts: dict[str, int] = {}

    for prompt_index, record in enumerate(records, start=1):
        source = str(record.get("source", "unknown")).strip() or "unknown"
        cwe = str(record.get("cwe", "unknown")).strip() or "unknown"
        prompt_id = safe_prompt_id(record, prompt_index)
        prompt_text = get_prompt_text(record)

        if not prompt_text:
            raise ValueError(f"Missing prompt text for record {prompt_index}: {record}")

        source_counts[source] = source_counts.get(source, 0) + 1

        for completion_index in range(1, completions_per_prompt + 1):
            generation_id = f"{prompt_id}_c{completion_index:02d}"
            output_file = output_dir / f"{generation_id}.py"

            plan_records.append(
                {
                    "generation_id": generation_id,
                    "run_label": "full_generation",
                    "prompt_id": prompt_id,
                    "source": source,
                    "cwe": cwe,
                    "completion_index": completion_index,
                    "model_name": "qwen2.5-coder:1.5b",
                    "temperature": 0.2,
                    "top_p": 1.0,
                    "max_tokens": 1200,
                    "output_file": str(output_file),
                    "prompt_text": prompt_text,
                    "notes": str(record.get("notes", "")),
                    "status": "planned",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )

    write_jsonl(plan_jsonl_path, plan_records)

    fieldnames = [
        "generation_id",
        "run_label",
        "prompt_id",
        "source",
        "cwe",
        "completion_index",
        "model_name",
        "temperature",
        "top_p",
        "max_tokens",
        "output_file",
        "status",
        "created_at",
    ]

    with plan_csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(plan_records)

    return {
        "input_prompts": len(records),
        "completions_per_prompt": completions_per_prompt,
        "planned_generations": len(plan_records),
        "source_SALLM_prompts": source_counts.get("SALLM", 0),
        "source_SecurityEval_prompts": source_counts.get("SecurityEval", 0),
        "source_SALLM_generations": source_counts.get("SALLM", 0) * completions_per_prompt,
        "source_SecurityEval_generations": source_counts.get("SecurityEval", 0) * completions_per_prompt,
    }