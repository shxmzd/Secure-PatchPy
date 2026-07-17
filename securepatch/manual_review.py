import csv
from pathlib import Path


def read_triaged_findings(input_csv: str | Path) -> list[dict]:
    """
    Read triaged findings from CSV.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"Triaged findings CSV not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def create_manual_review_template(
    triaged_findings: list[dict],
    output_csv: str | Path,
    max_items: int | None = None,
) -> None:
    """
    Create a manual review CSV template.

    The reviewer fills:
    - human_label: TP, FP, or UNCLEAR
    - human_reason: short explanation
    """
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    selected_findings = triaged_findings
    if max_items is not None:
        selected_findings = triaged_findings[:max_items]

    fieldnames = [
        "finding_id",
        "sample_id",
        "tool",
        "rule_id",
        "rule_name",
        "severity",
        "confidence",
        "cwe",
        "file_path",
        "line_start",
        "message",
        "code_snippet",
        "rule_triage_decision",
        "priority",
        "active_for_patching",
        "human_label",
        "human_reason",
    ]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for finding in selected_findings:
            row = {field: finding.get(field, "") for field in fieldnames}
            row["human_label"] = ""
            row["human_reason"] = ""
            writer.writerow(row)


def summarize_manual_labels(input_csv: str | Path) -> dict[str, int | float]:
    """
    Summarize manual labels and compute estimated precision.

    Precision is calculated only from TP and FP labels:
        TP / (TP + FP)

    UNCLEAR labels are counted but excluded from precision.
    """
    path = Path(input_csv)

    if not path.exists():
        raise FileNotFoundError(f"Manual review CSV not found: {path}")

    tp = 0
    fp = 0
    unclear = 0
    unlabeled = 0

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            label = row.get("human_label", "").strip().upper()

            if label == "TP":
                tp += 1
            elif label == "FP":
                fp += 1
            elif label == "UNCLEAR":
                unclear += 1
            else:
                unlabeled += 1

    denominator = tp + fp
    estimated_precision = tp / denominator if denominator > 0 else 0.0

    return {
        "TP": tp,
        "FP": fp,
        "UNCLEAR": unclear,
        "unlabeled": unlabeled,
        "estimated_precision": round(estimated_precision, 4),
    }