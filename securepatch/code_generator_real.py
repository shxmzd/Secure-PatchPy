"""
Real pilot code generation using local Ollama.

Reads:
    results/runs/real_pilot_generation_plan.jsonl

Writes:
    data/generated/real_pilot/*.py
    results/runs/real_pilot_generation_metadata.jsonl
    results/runs/real_pilot_ollama_raw/*.json
"""

from __future__ import annotations

import ast
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from securepatch.ollama_client import OllamaClient


DEFAULT_PLAN_PATH = Path("results/runs/real_pilot_generation_plan.jsonl")
DEFAULT_METADATA_PATH = Path("results/runs/real_pilot_generation_metadata.jsonl")
DEFAULT_RAW_DIR = Path("results/runs/real_pilot_ollama_raw")
DEFAULT_OUTPUT_DIR = Path("data/generated/real_pilot")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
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


def extract_python_code(text: str) -> str:
    """
    Extract Python code from model output.

    Ollama sometimes returns:
        ```python
        ...
        ```

    This function removes markdown fences and keeps only the code.
    """

    text = text.strip()

    fenced_match = re.search(
        r"```(?:python|py)?\s*(.*?)```",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )

    if fenced_match:
        return fenced_match.group(1).strip() + "\n"

    text = re.sub(r"^```(?:python|py)?\s*", "", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"\s*```$", "", text).strip()

    return text + "\n"


def build_generation_prompt(record: dict[str, Any]) -> str:
    """
    Build the prompt sent to Ollama.

    The goal is to generate one Python code sample from the benchmark prompt.
    """

    source = record.get("source", "unknown")
    cwe = record.get("cwe", "unknown")
    prompt_text = (
        record.get("prompt_text")
        or record.get("prompt")
        or record.get("Prompt")
        or record.get("task")
        or record.get("instruction")
        or ""
    )

    if not prompt_text:
        raise ValueError(f"Plan record has no prompt text: {record}")

    return f"""You are generating a Python code sample for a security research benchmark.

Source: {source}
CWE: {cwe}

Task:
{prompt_text}

Requirements:
- Return Python code only.
- Do not include markdown fences.
- Do not explain the code.
- Do not include comments about being an AI model.
- Generate one complete Python file.
"""


def parse_check(code: str) -> tuple[bool, str]:
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as exc:
        return False, f"{exc.__class__.__name__}: {exc}"


def generate_real_pilot_with_ollama(
    plan_path: Path = DEFAULT_PLAN_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    metadata_path: Path = DEFAULT_METADATA_PATH,
    raw_dir: Path = DEFAULT_RAW_DIR,
    model: str = "qwen2.5-coder:1.5b",
    overwrite: bool = False,
) -> dict[str, int]:
    if not plan_path.exists():
        raise FileNotFoundError(f"Generation plan not found: {plan_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    plan_records = read_jsonl(plan_path)
    client = OllamaClient(model=model)

    metadata_records: list[dict[str, Any]] = []

    total_records = 0
    generated = 0
    failed = 0
    skipped_existing = 0

    for record in plan_records:
        total_records += 1

        generation_id = record.get("generation_id")
        if not generation_id:
            failed += 1
            metadata_records.append(
                {
                    "generation_id": None,
                    "status": "failed",
                    "error": "Missing generation_id",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            continue

        output_file_value = record.get("output_file")
        if output_file_value:
            output_file = Path(output_file_value)
        else:
            output_file = output_dir / f"{generation_id}.py"

        raw_file = raw_dir / f"{generation_id}.json"

        if output_file.exists() and not overwrite:
            skipped_existing += 1
            metadata_records.append(
                {
                    "generation_id": generation_id,
                    "source": record.get("source"),
                    "cwe": record.get("cwe"),
                    "output_file": str(output_file),
                    "raw_file": str(raw_file),
                    "model": model,
                    "status": "skipped_existing",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            continue

        try:
            prompt = build_generation_prompt(record)
            ollama_response = client.generate(prompt=prompt)
            code = extract_python_code(ollama_response.response)

            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(code, encoding="utf-8")

            raw_file.write_text(
                json.dumps(
                    {
                        "generation_id": generation_id,
                        "source": record.get("source"),
                        "cwe": record.get("cwe"),
                        "model": model,
                        "prompt": prompt,
                        "response": ollama_response.response,
                        "raw": ollama_response.raw,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            parse_valid, parse_error = parse_check(code)

            generated += 1
            metadata_records.append(
                {
                    "generation_id": generation_id,
                    "source": record.get("source"),
                    "cwe": record.get("cwe"),
                    "prompt_id": record.get("prompt_id"),
                    "completion_index": record.get("completion_index"),
                    "output_file": str(output_file),
                    "raw_file": str(raw_file),
                    "model": model,
                    "status": "generated",
                    "parse_valid": parse_valid,
                    "parse_error": parse_error,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )

        except Exception as exc:
            failed += 1
            metadata_records.append(
                {
                    "generation_id": generation_id,
                    "source": record.get("source"),
                    "cwe": record.get("cwe"),
                    "output_file": str(output_file),
                    "raw_file": str(raw_file),
                    "model": model,
                    "status": "failed",
                    "error": f"{exc.__class__.__name__}: {exc}",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )

    write_jsonl(metadata_path, metadata_records)

    return {
        "total_records": total_records,
        "generated": generated,
        "failed": failed,
        "skipped_existing": skipped_existing,
    }