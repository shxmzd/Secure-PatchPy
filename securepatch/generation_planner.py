import csv
import json
from datetime import datetime, timezone
from pathlib import Path


def read_prompt_records(input_jsonl: str | Path) -> list[dict]:
    """
    Read internal SecurePatch-Py prompt records from JSONL.
    """
    path = Path(input_jsonl)

    if not path.exists():
        raise FileNotFoundError(f"Prompt JSONL not found: {path}")

    records: list[dict] = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            stripped = line.strip()

            if not stripped:
                continue

            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON in {path} on line {line_number}: {exc}"
                ) from exc

            required_fields = ["prompt_id", "source", "prompt_text"]

            for field in required_fields:
                if not record.get(field):
                    raise ValueError(
                        f"Prompt record on line {line_number} is missing {field}"
                    )

            records.append(record)

    return records


def select_balanced_pilot_prompts(
    records: list[dict],
    total_prompts: int = 5,
) -> list[dict]:
    """
    Select a small balanced pilot set from the real benchmark prompts.

    The method alternates sources where possible so the pilot includes both
    SecurityEval and SALLM.
    """
    if total_prompts <= 0:
        raise ValueError("total_prompts must be greater than zero")

    by_source: dict[str, list[dict]] = {}

    for record in records:
        source = str(record.get("source", "UNKNOWN"))
        by_source.setdefault(source, []).append(record)

    for source in by_source:
        by_source[source] = sorted(
            by_source[source],
            key=lambda row: str(row.get("prompt_id", "")),
        )

    ordered_sources = sorted(by_source.keys())

    selected: list[dict] = []
    source_indexes = {source: 0 for source in ordered_sources}

    while len(selected) < total_prompts:
        made_progress = False

        for source in ordered_sources:
            if len(selected) >= total_prompts:
                break

            index = source_indexes[source]
            source_records = by_source[source]

            if index < len(source_records):
                selected.append(source_records[index])
                source_indexes[source] += 1
                made_progress = True

        if not made_progress:
            break

    return selected


def build_generation_plan(
    selected_prompts: list[dict],
    completions_per_prompt: int,
    model_name: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
    output_dir: str | Path,
    run_label: str,
) -> list[dict]:
    """
    Build a generation plan without calling an LLM.

    Each row represents one future model completion.
    """
    if completions_per_prompt <= 0:
        raise ValueError("completions_per_prompt must be greater than zero")

    plan: list[dict] = []
    created_at = datetime.now(timezone.utc).isoformat()

    for prompt in selected_prompts:
        prompt_id = prompt["prompt_id"]

        for completion_index in range(1, completions_per_prompt + 1):
            generation_id = f"{prompt_id}_c{completion_index:02d}"
            output_file = Path(output_dir) / f"{generation_id}.py"

            plan.append(
                {
                    "generation_id": generation_id,
                    "run_label": run_label,
                    "prompt_id": prompt_id,
                    "source": prompt.get("source", ""),
                    "cwe": prompt.get("cwe", ""),
                    "completion_index": completion_index,
                    "model_name": model_name,
                    "temperature": temperature,
                    "top_p": top_p,
                    "max_tokens": max_tokens,
                    "output_file": str(output_file),
                    "prompt_text": prompt.get("prompt_text", ""),
                    "notes": prompt.get("notes", ""),
                    "status": "planned",
                    "created_at": created_at,
                }
            )

    return plan


def write_generation_plan_jsonl(plan: list[dict], output_jsonl: str | Path) -> None:
    """
    Write generation plan to JSONL.
    """
    output_path = Path(output_jsonl)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for row in plan:
            file.write(json.dumps(row) + "\n")


def write_generation_plan_csv(plan: list[dict], output_csv: str | Path) -> None:
    """
    Write generation plan to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not plan:
        output_path.write_text("", encoding="utf-8")
        return

    fieldnames = list(plan[0].keys())

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(plan)


def summarize_generation_plan(plan: list[dict]) -> dict[str, int]:
    """
    Summarize generation plan by source.
    """
    summary: dict[str, int] = {
        "planned_generations": len(plan),
    }

    unique_prompt_ids = {row.get("prompt_id", "") for row in plan}
    summary["unique_prompts"] = len(unique_prompt_ids)

    for row in plan:
        source = row.get("source", "UNKNOWN")
        key = f"source_{source}"
        summary[key] = summary.get(key, 0) + 1

    return summary