import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PromptRecord:
    prompt_id: str
    source: str
    prompt_text: str
    cwe: str | None = None
    notes: str | None = None


REQUIRED_FIELDS = {"prompt_id", "source", "prompt_text"}


def load_prompts(prompts_file: str | Path) -> list[PromptRecord]:
    """
    Load benchmark prompt records from a JSONL file.

    Each line must be a JSON object containing:
    - prompt_id
    - source
    - prompt_text

    Optional fields:
    - cwe
    - notes
    """
    path = Path(prompts_file)

    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")

    records: list[PromptRecord] = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            stripped = line.strip()

            if not stripped:
                continue

            try:
                data = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_number} in {path}: {exc}"
                ) from exc

            missing_fields = REQUIRED_FIELDS - data.keys()
            if missing_fields:
                raise ValueError(
                    f"Missing required fields on line {line_number}: "
                    f"{sorted(missing_fields)}"
                )

            prompt_id = str(data["prompt_id"]).strip()
            source = str(data["source"]).strip()
            prompt_text = str(data["prompt_text"]).strip()

            if not prompt_id:
                raise ValueError(f"Empty prompt_id on line {line_number}")

            if not source:
                raise ValueError(f"Empty source on line {line_number}")

            if not prompt_text:
                raise ValueError(f"Empty prompt_text on line {line_number}")

            records.append(
                PromptRecord(
                    prompt_id=prompt_id,
                    source=source,
                    prompt_text=prompt_text,
                    cwe=data.get("cwe"),
                    notes=data.get("notes"),
                )
            )

    return records


def count_prompts_by_source(records: list[PromptRecord]) -> dict[str, int]:
    """Count loaded prompt records by dataset source."""
    counts: dict[str, int] = {}

    for record in records:
        counts[record.source] = counts.get(record.source, 0) + 1

    return counts