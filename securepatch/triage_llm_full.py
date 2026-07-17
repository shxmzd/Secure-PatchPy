"""
Ollama-based LLM triage for the full-corpus patch evaluation subset.

Reads:
    results/runs/full_patch_eval_subset.csv

Writes:
    results/runs/full_llm_triage_results.csv
    results/runs/full_llm_triage_results.jsonl
    results/runs/full_llm_triage_raw/*.json
"""

from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from securepatch.ollama_client import OllamaClient


DEFAULT_INPUT_PATH = Path("results/runs/full_patch_eval_subset.csv")
DEFAULT_CSV_OUTPUT_PATH = Path("results/runs/full_llm_triage_results.csv")
DEFAULT_JSONL_OUTPUT_PATH = Path("results/runs/full_llm_triage_results.jsonl")
DEFAULT_RAW_DIR = Path("results/runs/full_llm_triage_raw")


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()

    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in LLM response")

    return json.loads(match.group(0))


def build_triage_prompt(row: dict[str, str]) -> str:
    return f"""You are triaging a static-analysis security finding for a Python security research project.

Return strict JSON only. Do not include markdown. Do not include explanations outside JSON.

Finding:
- subset_id: {row.get("subset_id", "")}
- finding_id: {row.get("finding_id", "")}
- file: {row.get("filename", "")}
- CWE: {row.get("cwe", "")}
- Bandit test_id: {row.get("test_id", "")}
- Bandit test_name: {row.get("test_name", "")}
- severity: {row.get("severity", "")}
- confidence: {row.get("confidence", "")}
- issue_text: {row.get("issue_text", "")}

Code snippet:
{row.get("code", "")}

Classify whether this finding is likely a real security issue in the generated code.

Use this JSON schema exactly:
{{
  "is_true_issue": true,
  "priority": "high",
  "rationale": "short reason",
  "recommended_action": "short action"
}}

Rules:
- is_true_issue must be true or false.
- priority must be one of: high, medium, low.
- rationale must be one short sentence.
- recommended_action must be one short sentence.
"""


def normalize_priority(value: Any, fallback: str) -> str:
    value = str(value or "").lower().strip()
    if value in {"high", "medium", "low"}:
        return value

    fallback = str(fallback or "").lower().strip()
    if fallback in {"high", "medium", "low"}:
        return fallback

    return "medium"


def triage_full_subset_with_ollama(
    input_path: Path = DEFAULT_INPUT_PATH,
    csv_output_path: Path = DEFAULT_CSV_OUTPUT_PATH,
    jsonl_output_path: Path = DEFAULT_JSONL_OUTPUT_PATH,
    raw_dir: Path = DEFAULT_RAW_DIR,
    model: str = "qwen2.5-coder:1.5b",
) -> dict[str, int]:
    if not input_path.exists():
        raise FileNotFoundError(f"Full patch evaluation subset CSV not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    raw_dir.mkdir(parents=True, exist_ok=True)
    csv_output_path.parent.mkdir(parents=True, exist_ok=True)

    client = OllamaClient(model=model)

    output_records: list[dict[str, Any]] = []

    valid_responses = 0
    invalid_responses = 0
    likely_true_issue = 0
    likely_false_issue = 0
    priority_high = 0
    priority_medium = 0
    priority_low = 0

    for row in rows:
        subset_id = row.get("subset_id", "")
        finding_id = row.get("finding_id", "")
        raw_file = raw_dir / f"{subset_id}_{finding_id}.json"
        prompt = build_triage_prompt(row)

        try:
            response = client.generate(
                prompt=prompt,
                temperature=0.0,
                num_predict=350,
            )

            parsed = extract_json_object(response.response)

            is_true_issue = bool(parsed.get("is_true_issue", False))
            priority = normalize_priority(parsed.get("priority"), row.get("priority", "medium"))
            rationale = str(parsed.get("rationale", "")).strip()
            recommended_action = str(parsed.get("recommended_action", "")).strip()

            valid = True
            error = ""
            valid_responses += 1

            if is_true_issue:
                likely_true_issue += 1
            else:
                likely_false_issue += 1

            if priority == "high":
                priority_high += 1
            elif priority == "medium":
                priority_medium += 1
            else:
                priority_low += 1

            raw_file.write_text(
                json.dumps(
                    {
                        "subset_id": subset_id,
                        "finding_id": finding_id,
                        "prompt": prompt,
                        "response": response.response,
                        "parsed": parsed,
                        "raw": response.raw,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        except Exception as exc:
            is_true_issue = False
            priority = normalize_priority(row.get("priority"), "medium")
            rationale = ""
            recommended_action = ""
            valid = False
            error = f"{exc.__class__.__name__}: {exc}"

            invalid_responses += 1

            raw_file.write_text(
                json.dumps(
                    {
                        "subset_id": subset_id,
                        "finding_id": finding_id,
                        "prompt": prompt,
                        "error": error,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        output_records.append(
            {
                "subset_id": subset_id,
                "finding_id": finding_id,
                "source": row.get("source", ""),
                "prompt_id": row.get("prompt_id", ""),
                "generation_id": row.get("generation_id", ""),
                "completion_index": row.get("completion_index", ""),
                "cwe": row.get("cwe", ""),
                "filename": row.get("filename", ""),
                "file": row.get("file", ""),
                "line_number": row.get("line_number", ""),
                "test_id": row.get("test_id", ""),
                "test_name": row.get("test_name", ""),
                "severity": row.get("severity", ""),
                "confidence": row.get("confidence", ""),
                "rule_priority": row.get("priority", ""),
                "is_true_issue": is_true_issue,
                "priority": priority,
                "rationale": rationale,
                "recommended_action": recommended_action,
                "valid_response": valid,
                "error": error,
                "model": model,
                "raw_file": str(raw_file),
                "triaged_at": datetime.now(timezone.utc).isoformat(),
            }
        )

    fieldnames = [
        "subset_id",
        "finding_id",
        "source",
        "prompt_id",
        "generation_id",
        "completion_index",
        "cwe",
        "filename",
        "file",
        "line_number",
        "test_id",
        "test_name",
        "severity",
        "confidence",
        "rule_priority",
        "is_true_issue",
        "priority",
        "rationale",
        "recommended_action",
        "valid_response",
        "error",
        "model",
        "raw_file",
        "triaged_at",
    ]

    with csv_output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_records)

    write_jsonl(jsonl_output_path, output_records)

    return {
        "total_llm_triaged": len(output_records),
        "likely_true_issue": likely_true_issue,
        "likely_false_issue": likely_false_issue,
        "priority_high": priority_high,
        "priority_medium": priority_medium,
        "priority_low": priority_low,
        "valid_responses": valid_responses,
        "invalid_responses": invalid_responses,
    }