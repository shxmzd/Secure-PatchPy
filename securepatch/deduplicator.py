import csv
import hashlib
from pathlib import Path


def calculate_file_hash(file_path: str | Path) -> str:
    """
    Calculate a SHA256 hash for a file.

    Args:
        file_path: Path to the file.

    Returns:
        SHA256 hash string.
    """
    path = Path(file_path)
    file_bytes = path.read_bytes()
    return hashlib.sha256(file_bytes).hexdigest()


def detect_duplicates(input_dir: str | Path) -> list[dict]:
    """
    Detect exact duplicate Python files in a directory.

    Args:
        input_dir: Directory containing generated Python files.

    Returns:
        A list of duplicate-report rows.
    """
    directory = Path(input_dir)

    if not directory.exists():
        raise FileNotFoundError(f"Input directory not found: {directory}")

    seen_hashes: dict[str, str] = {}
    results: list[dict] = []

    for file_path in sorted(directory.glob("*.py")):
        file_hash = calculate_file_hash(file_path)
        file_name = file_path.name

        if file_hash in seen_hashes:
            is_duplicate = "true"
            duplicate_of = seen_hashes[file_hash]
        else:
            is_duplicate = "false"
            duplicate_of = ""
            seen_hashes[file_hash] = file_name

        results.append(
            {
                "file_path": str(file_path),
                "file_name": file_name,
                "file_hash": file_hash,
                "is_duplicate": is_duplicate,
                "duplicate_of": duplicate_of,
            }
        )

    return results


def write_duplicate_report_csv(results: list[dict], output_csv: str | Path) -> None:
    """
    Write duplicate detection results to CSV.
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "file_path",
        "file_name",
        "file_hash",
        "is_duplicate",
        "duplicate_of",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def summarize_duplicates(results: list[dict]) -> dict[str, int]:
    """
    Summarize duplicate detection output.
    """
    total = len(results)
    duplicates = sum(1 for row in results if row["is_duplicate"] == "true")
    unique = total - duplicates

    return {
        "total_files": total,
        "unique_files": unique,
        "duplicate_files": duplicates,
    }