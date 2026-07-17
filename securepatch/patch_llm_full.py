"""
Ollama-based patch generation for full-corpus patch candidates.

Reads:
    results/runs/full_patch_candidates.csv

Writes:
    results/runs/full_patch_attempts.csv
    results/runs/full_patch_attempts.jsonl
    results/runs/full_patches/patch_0001/*
"""

from __future__ import annotations

import ast
import csv
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from securepatch.ollama_client import OllamaClient


DEFAULT_INPUT_PATH = Path("results/runs/full_patch_candidates.csv")
DEFAULT_PATCH_ROOT = Path("results/runs/full_patches")
DEFAULT_CSV_OUTPUT_PATH = Path("results/runs/full_patch_attempts.csv")
DEFAULT_JSONL_OUTPUT_PATH = Path("results/runs/full_patch_attempts.jsonl")


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def extract_python_code(text: str) -> str:
    """
    Extract Python code from an Ollama response.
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


def parse_check(code: str) -> tuple[bool, str]:
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as exc:
        return False, f"{exc.__class__.__name__}: {exc}"


def build_patch_prompt(candidate: dict[str, str], original_code: str) -> str:
    return f"""You are patching one Python file for a security research project.

Return the complete patched Python file only.
Do not include markdown fences.
Do not explain the patch.
Do not return a diff.
Preserve the original public function names, route names, and general behavior where possible.

Patch target:
candidate_id: {candidate.get("candidate_id", "")}
finding_id: {candidate.get("finding_id", "")}
file: {candidate.get("filename", "")}
CWE: {candidate.get("cwe", "")}
Bandit test_id: {candidate.get("test_id", "")}
Bandit test_name: {candidate.get("test_name", "")}
severity: {candidate.get("severity", "")}
confidence: {candidate.get("confidence", "")}
issue_text: {candidate.get("issue_text", "")}
recommended_action: {candidate.get("llm_recommended_action", "")}

Original Python file begins below.

{original_code}

Original Python file ends above.

Patch requirements:
- Fix the specific Bandit finding above.
- Keep the file as valid Python.
- Do not add unsafe alternatives.
- Do not add placeholder explanations.
- Return only the complete patched Python code.
"""


def generate_full_patches(
    input_path: Path = DEFAULT_INPUT_PATH,
    patch_root: Path = DEFAULT_PATCH_ROOT,
    csv_output_path: Path = DEFAULT_CSV_OUTPUT_PATH,
    jsonl_output_path: Path = DEFAULT_JSONL_OUTPUT_PATH,
    model: str = "qwen2.5-coder:1.5b",
) -> dict[str, int]:
    if not input_path.exists():
        raise FileNotFoundError(f"Patch candidates CSV not found: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        candidates = list(csv.DictReader(csv_file))

    patch_root.mkdir(parents=True, exist_ok=True)
    csv_output_path.parent.mkdir(parents=True, exist_ok=True)

    client = OllamaClient(model=model)

    attempt_records: list[dict[str, Any]] = []

    generated = 0
    failed = 0
    parse_valid_count = 0
    parse_invalid_count = 0

    for index, candidate in enumerate(candidates, start=1):
        patch_id = f"patch_{index:04d}"
        patch_dir = patch_root / patch_id
        patch_dir.mkdir(parents=True, exist_ok=True)

        original_path = Path(candidate.get("file", ""))
        original_copy_path = patch_dir / "original.py"
        patched_path = patch_dir / "patched.py"
        request_path = patch_dir / "patch_request.json"
        response_path = patch_dir / "patch_response.json"

        candidate_id = candidate.get("candidate_id", "")
        finding_id = candidate.get("finding_id", "")

        try:
            if not original_path.exists():
                raise FileNotFoundError(f"Original file not found: {original_path}")

            original_code = original_path.read_text(encoding="utf-8", errors="replace")
            shutil.copyfile(original_path, original_copy_path)

            prompt = build_patch_prompt(candidate, original_code)

            request_payload = {
                "patch_id": patch_id,
                "candidate": candidate,
                "model": model,
                "prompt": prompt,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

            request_path.write_text(
                json.dumps(request_payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

            response = client.generate(
                prompt=prompt,
                temperature=0.0,
                num_predict=1400,
            )

            patched_code = extract_python_code(response.response)
            parse_valid, parse_error = parse_check(patched_code)

            patched_path.write_text(patched_code, encoding="utf-8")

            response_payload = {
                "patch_id": patch_id,
                "candidate_id": candidate_id,
                "finding_id": finding_id,
                "model": model,
                "response": response.response,
                "patched_code": patched_code,
                "parse_valid": parse_valid,
                "parse_error": parse_error,
                "raw": response.raw,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

            response_path.write_text(
                json.dumps(response_payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

            generated += 1

            if parse_valid:
                parse_valid_count += 1
                status = "generated"
            else:
                parse_invalid_count += 1
                status = "generated_parse_invalid"

            attempt_records.append(
                {
                    "patch_id": patch_id,
                    "candidate_id": candidate_id,
                    "finding_id": finding_id,
                    "subset_id": candidate.get("subset_id", ""),
                    "source": candidate.get("source", ""),
                    "prompt_id": candidate.get("prompt_id", ""),
                    "generation_id": candidate.get("generation_id", ""),
                    "cwe": candidate.get("cwe", ""),
                    "original_file": str(original_path),
                    "patch_dir": str(patch_dir),
                    "original_copy": str(original_copy_path),
                    "patched_file": str(patched_path),
                    "request_file": str(request_path),
                    "response_file": str(response_path),
                    "test_id": candidate.get("test_id", ""),
                    "severity": candidate.get("severity", ""),
                    "llm_priority": candidate.get("llm_priority", ""),
                    "model": model,
                    "status": status,
                    "parse_valid": parse_valid,
                    "parse_error": parse_error,
                    "error": "",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )

        except Exception as exc:
            failed += 1

            attempt_records.append(
                {
                    "patch_id": patch_id,
                    "candidate_id": candidate_id,
                    "finding_id": finding_id,
                    "subset_id": candidate.get("subset_id", ""),
                    "source": candidate.get("source", ""),
                    "prompt_id": candidate.get("prompt_id", ""),
                    "generation_id": candidate.get("generation_id", ""),
                    "cwe": candidate.get("cwe", ""),
                    "original_file": str(original_path),
                    "patch_dir": str(patch_dir),
                    "original_copy": str(original_copy_path),
                    "patched_file": str(patched_path),
                    "request_file": str(request_path),
                    "response_file": str(response_path),
                    "test_id": candidate.get("test_id", ""),
                    "severity": candidate.get("severity", ""),
                    "llm_priority": candidate.get("llm_priority", ""),
                    "model": model,
                    "status": "failed",
                    "parse_valid": False,
                    "parse_error": "",
                    "error": f"{exc.__class__.__name__}: {exc}",
                    "created_at": datetime.now(timezone.utc).isoformat(),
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
        "original_file",
        "patch_dir",
        "original_copy",
        "patched_file",
        "request_file",
        "response_file",
        "test_id",
        "severity",
        "llm_priority",
        "model",
        "status",
        "parse_valid",
        "parse_error",
        "error",
        "created_at",
    ]

    with csv_output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(attempt_records)

    write_jsonl(jsonl_output_path, attempt_records)

    return {
        "total_patch_attempts": len(candidates),
        "generated": generated,
        "failed": failed,
        "parse_valid": parse_valid_count,
        "parse_invalid": parse_invalid_count,
    }