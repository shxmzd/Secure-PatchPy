"""
Generate JSON and HTML reports for the full SecurePatch-Py experiment.

Reads:
    results/runs/full_metrics_summary.json
    results/runs/full_verification_results.csv
    results/runs/full_patch_candidates.csv
    results/runs/full_bandit_scan_metadata.json

Writes:
    results/runs/full_summary_report.json
    results/runs/full_summary_report.html
"""

from __future__ import annotations

import csv
import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RUNS_DIR = Path("results/runs")

METRICS_PATH = RUNS_DIR / "full_metrics_summary.json"
VERIFICATION_PATH = RUNS_DIR / "full_verification_results.csv"
PATCH_CANDIDATES_PATH = RUNS_DIR / "full_patch_candidates.csv"
BANDIT_METADATA_PATH = RUNS_DIR / "full_bandit_scan_metadata.json"

OUTPUT_JSON = RUNS_DIR / "full_summary_report.json"
OUTPUT_HTML = RUNS_DIR / "full_summary_report.html"


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def render_metric_table(metrics: dict[str, Any]) -> str:
    rows = []
    for key, value in metrics.items():
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(key))}</td>"
            f"<td>{html.escape(str(value))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def render_rows(rows: list[dict[str, str]], fields: list[str]) -> str:
    rendered = []

    for row in rows:
        cells = []
        for field in fields:
            value = row.get(field, "")
            cells.append(f"<td>{html.escape(str(value))}</td>")
        rendered.append("<tr>" + "".join(cells) + "</tr>")

    return "\n".join(rendered)


def render_counter_table(counter: dict[str, int]) -> str:
    rows = []
    for key, value in sorted(counter.items(), key=lambda item: (-item[1], item[0])):
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(key))}</td>"
            f"<td>{html.escape(str(value))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def generate_full_report() -> dict[str, Any]:
    metrics = read_json(METRICS_PATH)
    verification_rows = read_csv(VERIFICATION_PATH)
    patch_candidate_rows = read_csv(PATCH_CANDIDATES_PATH)
    bandit_metadata = read_json(BANDIT_METADATA_PATH)

    verification_decisions = Counter(row.get("decision", "") for row in verification_rows)
    candidate_test_ids = Counter(row.get("test_id", "") for row in patch_candidate_rows)
    bandit_test_ids = bandit_metadata.get("test_id_counts", {})

    report = {
        "run_label": "full",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "important_note": (
            "This report is based on the full SecurePatch-Py experiment using local Ollama "
            "qwen2.5-coder:1.5b. Full generation, scanning, normalization and triage were "
            "performed on the generated corpus. LLM triage and patching were performed on a "
            "feasible 50-finding subset."
        ),
        "metrics": metrics,
        "verification_decisions": dict(verification_decisions),
        "candidate_test_ids": dict(candidate_test_ids),
        "bandit_test_ids": bandit_test_ids,
        "verification_results": verification_rows,
        "patch_candidates": patch_candidate_rows,
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    verification_fields = [
        "patch_id",
        "finding_id",
        "test_id",
        "decision",
        "reason",
        "original_total_findings",
        "patched_total_findings",
        "original_medium_high_findings",
        "patched_medium_high_findings",
    ]

    candidate_fields = [
        "candidate_id",
        "finding_id",
        "source",
        "cwe",
        "filename",
        "test_id",
        "severity",
        "llm_priority",
    ]

    html_text = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>SecurePatch-Py Full Experiment Report</title>
  <style>
    body {{
      font-family: Arial, sans-serif;
      margin: 32px;
      line-height: 1.45;
      color: #222;
    }}
    h1, h2 {{
      color: #111;
    }}
    .note {{
      background: #fff4cc;
      border: 1px solid #e0c96a;
      padding: 12px;
      margin-bottom: 20px;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(4, minmax(120px, 1fr));
      gap: 12px;
      margin: 20px 0;
    }}
    .card {{
      border: 1px solid #ddd;
      border-radius: 8px;
      padding: 12px;
      background: #fafafa;
    }}
    .card .value {{
      font-size: 24px;
      font-weight: bold;
    }}
    table {{
      border-collapse: collapse;
      width: 100%;
      margin-bottom: 28px;
      font-size: 14px;
    }}
    th, td {{
      border: 1px solid #ddd;
      padding: 8px;
      vertical-align: top;
    }}
    th {{
      background: #f0f0f0;
      text-align: left;
    }}
  </style>
</head>
<body>
  <h1>SecurePatch-Py Full Experiment Report</h1>

  <div class="note">
    <strong>Important:</strong>
    This report is based on the full SecurePatch-Py experiment using local Ollama qwen2.5-coder:1.5b.
    Full generation, scanning, normalization and rule triage were performed on the generated corpus.
    LLM triage and patching were performed on a feasible 50-finding subset.
    The verified patch success rate is {html.escape(str(metrics.get("verified_patch_success_rate_percent", "")))}%.
  </div>

  <h2>Key Results</h2>
  <div class="summary">
    <div class="card">
      <div>Generated files</div>
      <div class="value">{html.escape(str(metrics.get("generated_files", "")))}</div>
    </div>
    <div class="card">
      <div>Valid Python files</div>
      <div class="value">{html.escape(str(metrics.get("parse_valid", "")))}</div>
    </div>
    <div class="card">
      <div>Bandit findings</div>
      <div class="value">{html.escape(str(metrics.get("bandit_total_findings", "")))}</div>
    </div>
    <div class="card">
      <div>Verified patches</div>
      <div class="value">{html.escape(str(metrics.get("verified_patches", "")))}</div>
    </div>
  </div>

  <h2>Metrics</h2>
  <table>
    <tr><th>Metric</th><th>Value</th></tr>
    {render_metric_table(metrics)}
  </table>

  <h2>Patch Verification Decision Counts</h2>
  <table>
    <tr><th>Decision</th><th>Count</th></tr>
    {render_counter_table(dict(verification_decisions))}
  </table>

  <h2>Patch Candidate Test IDs</h2>
  <table>
    <tr><th>Bandit test_id</th><th>Count</th></tr>
    {render_counter_table(dict(candidate_test_ids))}
  </table>

  <h2>Patch Verification Results</h2>
  <table>
    <tr>
      {''.join(f'<th>{html.escape(field)}</th>' for field in verification_fields)}
    </tr>
    {render_rows(verification_rows, verification_fields)}
  </table>

  <h2>Patch Candidates</h2>
  <table>
    <tr>
      {''.join(f'<th>{html.escape(field)}</th>' for field in candidate_fields)}
    </tr>
    {render_rows(patch_candidate_rows, candidate_fields)}
  </table>

</body>
</html>
"""

    OUTPUT_HTML.write_text(html_text, encoding="utf-8")

    return {
        "report_json": str(OUTPUT_JSON),
        "report_html": str(OUTPUT_HTML),
        "generated_files": metrics.get("generated_files", ""),
        "bandit_total_findings": metrics.get("bandit_total_findings", ""),
        "verified_patch_success_rate_percent": metrics.get("verified_patch_success_rate_percent", ""),
        "verified_patches": metrics.get("verified_patches", ""),
        "target_remains": metrics.get("target_remains", ""),
        "regressions": metrics.get("regressions", ""),
    }