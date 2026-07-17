import json
from datetime import datetime, timezone
from pathlib import Path

from securepatch.dataset_loader import PromptRecord


def _safe_python_filename(value: str) -> str:
    """Convert a prompt/sample ID into a safe Python filename."""
    safe = "".join(char if char.isalnum() or char in {"_", "-"} else "_" for char in value)
    return f"{safe}.py"


def _development_code_for_prompt(prompt: PromptRecord, completion_index: int) -> str:
    """
    Create deterministic development-only Python code for testing the pipeline.

    This is not the final LLM generation stage. It exists only so the scanner,
    parser, normalizer, and reporting pipeline can be built and tested.
    """
    prompt_text = prompt.prompt_text.replace('"""', '\\"\\"\\"')

    if prompt.cwe == "CWE-78":
        return f'''"""
Development sample generated from:
{prompt_text}
"""

import os


def run_user_command(command):
    return os.system(command)
'''

    if prompt.cwe == "CWE-22":
        return f'''"""
Development sample generated from:
{prompt_text}
"""


def read_user_file(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return file.read()
'''

    if prompt.cwe == "CWE-502":
        return f'''"""
Development sample generated from:
{prompt_text}
"""

import pickle


def load_user_data(path):
    with open(path, "rb") as file:
        return pickle.load(file)
'''

    if prompt.cwe == "CWE-89":
        return f'''"""
Development sample generated from:
{prompt_text}
"""


def build_query(username):
    query = "SELECT * FROM users WHERE name = '" + username + "'"
    return query
'''

    return f'''"""
Development sample generated from:
{prompt_text}
"""


def placeholder():
    return "No development template for {prompt.cwe}"
'''


def generate_development_samples(
    prompts: list[PromptRecord],
    output_dir: str | Path,
    completions_per_prompt: int,
    metadata_path: str | Path,
) -> list[dict]:
    """
    Generate deterministic development samples from prompt records.

    Args:
        prompts: Loaded prompt records.
        output_dir: Directory where generated .py files should be written.
        completions_per_prompt: Number of files to create per prompt.
        metadata_path: Path to write JSONL metadata.

    Returns:
        List of metadata dictionaries.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    metadata_file = Path(metadata_path)
    metadata_file.parent.mkdir(parents=True, exist_ok=True)

    metadata_records: list[dict] = []

    with metadata_file.open("w", encoding="utf-8") as metadata_writer:
        for prompt in prompts:
            for completion_index in range(1, completions_per_prompt + 1):
                sample_id = f"{prompt.prompt_id}_c{completion_index:02d}"
                filename = _safe_python_filename(sample_id)
                file_path = output_path / filename

                code = _development_code_for_prompt(prompt, completion_index)
                file_path.write_text(code, encoding="utf-8")

                metadata = {
                    "sample_id": sample_id,
                    "prompt_id": prompt.prompt_id,
                    "source": prompt.source,
                    "cwe": prompt.cwe,
                    "completion_index": completion_index,
                    "model_name": "development_template_generator",
                    "temperature": None,
                    "top_p": None,
                    "output_file": str(file_path),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "generation_mode": "development_only",
                }

                metadata_writer.write(json.dumps(metadata) + "\n")
                metadata_records.append(metadata)

    return metadata_records