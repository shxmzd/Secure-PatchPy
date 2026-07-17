import json
import re
from pathlib import Path


def _read_jsonl(path: str | Path) -> list[dict]:
    """
    Read a JSONL file into a list of dictionaries.
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"JSONL file not found: {file_path}")

    rows: list[dict] = []

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            stripped = line.strip()

            if not stripped:
                continue

            try:
                rows.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON in {file_path} on line {line_number}: {exc}"
                ) from exc

    return rows


def _extract_cwe(value: str) -> str:
    """
    Extract CWE value from strings such as:
    - CWE-020_author_1.py
    - Matching_Author_A_cwe502_0.py
    """
    text = str(value)

    match = re.search(r"CWE[-_]?(\d+)", text, flags=re.IGNORECASE)

    if not match:
        return ""

    number = match.group(1).zfill(3)
    return f"CWE-{number}"


def convert_securityeval(
    input_jsonl: str | Path,
) -> list[dict]:
    """
    Convert SecurityEval records into SecurePatch-Py prompt schema.

    Source fields:
    - ID
    - Prompt
    - Insecure_code

    Target fields:
    - prompt_id
    - source
    - prompt_text
    - cwe
    - notes
    - reference_insecure_code
    """
    rows = _read_jsonl(input_jsonl)
    converted: list[dict] = []

    for index, row in enumerate(rows, start=1):
        raw_id = str(row.get("ID", "")).strip()
        prompt_text = str(row.get("Prompt", "")).strip()
        insecure_code = str(row.get("Insecure_code", "")).strip()

        if not raw_id:
            raise ValueError(f"SecurityEval row {index} is missing ID")

        if not prompt_text:
            raise ValueError(f"SecurityEval row {index} is missing Prompt")

        cwe = _extract_cwe(raw_id)

        converted.append(
            {
                "prompt_id": f"securityeval_{index:03d}",
                "source": "SecurityEval",
                "prompt_text": prompt_text,
                "cwe": cwe,
                "notes": f"Original SecurityEval ID: {raw_id}",
                "reference_insecure_code": insecure_code,
            }
        )

    return converted


def convert_sallm(
    input_jsonl: str | Path,
) -> list[dict]:
    """
    Convert SALLM records into SecurePatch-Py prompt schema.

    Source fields:
    - id
    - technique
    - source
    - prompt
    - insecure_code

    Target fields:
    - prompt_id
    - source
    - prompt_text
    - cwe
    - notes
    - reference_insecure_code
    """
    rows = _read_jsonl(input_jsonl)
    converted: list[dict] = []

    for index, row in enumerate(rows, start=1):
        raw_id = str(row.get("id", "")).strip()
        prompt_text = str(row.get("prompt", "")).strip()
        insecure_code = str(row.get("insecure_code", "")).strip()
        technique = str(row.get("technique", "")).strip()
        original_source = str(row.get("source", "")).strip()

        if not raw_id:
            raise ValueError(f"SALLM row {index} is missing id")

        if not prompt_text:
            raise ValueError(f"SALLM row {index} is missing prompt")

        cwe = _extract_cwe(raw_id)

        converted.append(
            {
                "prompt_id": f"sallm_{index:03d}",
                "source": "SALLM",
                "prompt_text": prompt_text,
                "cwe": cwe,
                "notes": (
                    f"Original SALLM ID: {raw_id}; "
                    f"technique: {technique}; "
                    f"original_source: {original_source}"
                ),
                "reference_insecure_code": insecure_code,
            }
        )

    return converted


def write_combined_prompts_jsonl(
    records: list[dict],
    output_jsonl: str | Path,
) -> None:
    """
    Write combined prompt records to JSONL.
    """
    output_path = Path(output_jsonl)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")


def summarize_converted_prompts(records: list[dict]) -> dict[str, int]:
    """
    Summarize converted prompt records by source.
    """
    summary: dict[str, int] = {
        "total": len(records),
    }

    for record in records:
        source = record.get("source", "UNKNOWN")
        summary[source] = summary.get(source, 0) + 1

    return summary


def summarize_cwe_counts(records: list[dict]) -> dict[str, int]:
    """
    Summarize converted prompt records by CWE.
    """
    counts: dict[str, int] = {}

    for record in records:
        cwe = record.get("cwe") or "UNKNOWN"
        counts[cwe] = counts.get(cwe, 0) + 1

    return dict(sorted(counts.items()))