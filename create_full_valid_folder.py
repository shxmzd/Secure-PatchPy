import csv
import shutil
from pathlib import Path

parse_results = Path("results/runs/full_parse_results.csv")
valid_dir = Path("data/generated/full_valid")

if valid_dir.exists():
    shutil.rmtree(valid_dir)

valid_dir.mkdir(parents=True, exist_ok=True)

copied = 0
invalid = 0

with parse_results.open("r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)

    for row in reader:
        src = Path(row["file"])

        if row["parse_valid"].strip().lower() == "true":
            dst = valid_dir / src.name
            shutil.copyfile(src, dst)
            copied += 1
        else:
            invalid += 1

print(f"copied_valid_files: {copied}")
print(f"invalid_files_skipped: {invalid}")
print(f"valid_dir: {valid_dir}")