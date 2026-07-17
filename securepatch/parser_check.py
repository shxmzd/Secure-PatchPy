import ast
import csv
from pathlib import Path


def check_python_file(file_path: str | Path) -> dict:
    """
    Check whether a Python file can be parsed successfully.

    Args:
        file_path: Path to a Python file.

    Returns:
        A dictionary containing parse status and any error details.
    """
    path = Path(file_path)

    try:
        source = path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(path))

        return {
            "file_path": str(path),
            "parse_status": "valid",
            "error_type": "",
            "error_message": "",
        }

    except SyntaxError as exc:
        return {
            "file_path": str(path),
            "parse_status": "invalid",
            "error_type": "SyntaxError",
            "error_message": str(exc),
        }

    except UnicodeDecodeError as exc:
        return {
            "file_path": str(path),
            "parse_status": "invalid",
            "error_type": "UnicodeDecodeError",
            "error_message": str(exc),
        }


def check_python_directory(input_dir: str | Path) -> list[dict]:
    """
    Check all Python files inside a directory.

    Args:
        input_dir: Directory containing generated Python files.

    Returns:
        A list of parse-check result dictionaries.
    """
    directory = Path(input_dir)

    if not directory.exists():
        raise FileNotFoundError(f"Input directory not found: {directory}")

    results: list[dict] = []

    for file_path in sorted(directory.glob("*.py")):
        results.append(check_python_file(file_path))

    return results


def write_parse_results_csv(results: list[dict], output_csv: str | Path) -> None:
    """
    Write parse-check results to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["file_path", "parse_status", "error_type", "error_message"]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def summarize_parse_results(results: list[dict]) -> dict[str, int]:
    """
    Count valid and invalid parse results.
    """
    summary = {"valid": 0, "invalid": 0}

    for result in results:
        status = result["parse_status"]
        summary[status] = summary.get(status, 0) + 1

    return summary