import csv
import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any


def _read_csv_rows(path: str | Path) -> list[dict]:
    """
    Read CSV rows. If the file does not exist, return an empty list.
    """
    file_path = Path(path)

    if not file_path.exists() or file_path.stat().st_size == 0:
        return []

    with file_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def _read_json(path: str | Path) -> dict[str, Any]:
    """
    Read a JSON file. If it does not exist, return an empty dictionary.
    """
    file_path = Path(path)

    if not file_path.exists() or file_path.stat().st_size == 0:
        return {}

    return json.loads(file_path.read_text(encoding="utf-8"))


def _limit_rows(rows: list[dict], limit: int = 10) -> list[dict]:
    """
    Return a limited number of rows for the HTML report.
    """
    return rows[:limit]


def build_report_data(results_dir: str | Path = "results/runs") -> dict[str, Any]:
    """
    Build a structured report object from existing SecurePatch-Py artefacts.
    """
    base = Path(results_dir)

    metrics = _read_json(base / "metrics_summary.json")
    normalized_findings = _read_csv_rows(base / "normalized_findings.csv")
    triaged_findings = _read_csv_rows(base / "triaged_findings.csv")
    llm_triage_results = _read_csv_rows(base / "llm_triage_results.csv")
    patch_candidates = _read_csv_rows(base / "patch_candidates.csv")
    patch_attempts = _read_csv_rows(base / "patch_attempts.csv")
    verification_results = _read_csv_rows(base / "verification_results.csv")

    report = {
        "report_metadata": {
            "project": "SecurePatch-Py",
            "report_type": "development_pipeline_summary",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "results_dir": str(base),
        },
        "metrics_summary": metrics,
        "artefact_counts": {
            "normalized_findings": len(normalized_findings),
            "triaged_findings": len(triaged_findings),
            "llm_triage_results": len(llm_triage_results),
            "patch_candidates": len(patch_candidates),
            "patch_attempts": len(patch_attempts),
            "verification_results": len(verification_results),
        },
        "evidence_samples": {
            "normalized_findings": _limit_rows(normalized_findings),
            "triaged_findings": _limit_rows(triaged_findings),
            "llm_triage_results": _limit_rows(llm_triage_results),
            "patch_candidates": _limit_rows(patch_candidates),
            "patch_attempts": _limit_rows(patch_attempts),
            "verification_results": _limit_rows(verification_results),
        },
    }

    return report


def write_report_json(report: dict[str, Any], output_json: str | Path) -> None:
    """
    Write the report object as JSON.
    """
    output_path = Path(output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )


def _html_table_from_dict(title: str, data: dict[str, Any]) -> str:
    """
    Create an HTML table from a dictionary.
    """
    rows = []

    for key, value in data.items():
        if isinstance(value, dict):
            value = json.dumps(value, indent=2)

        rows.append(
            "<tr>"
            f"<td>{escape(str(key))}</td>"
            f"<td><pre>{escape(str(value))}</pre></td>"
            "</tr>"
        )

    return f"""
    <h2>{escape(title)}</h2>
    <table>
      <thead>
        <tr><th>Metric</th><th>Value</th></tr>
      </thead>
      <tbody>
        {''.join(rows)}
      </tbody>
    </table>
    """


def _html_table_from_rows(title: str, rows: list[dict]) -> str:
    """
    Create an HTML table from a list of dictionaries.
    """
    if not rows:
        return f"<h2>{escape(title)}</h2><p>No records found.</p>"

    headers = list(rows[0].keys())

    header_html = "".join(f"<th>{escape(str(header))}</th>" for header in headers)

    body_rows = []

    for row in rows:
        cells = "".join(
            f"<td><pre>{escape(str(row.get(header, '')))}</pre></td>"
            for header in headers
        )
        body_rows.append(f"<tr>{cells}</tr>")

    return f"""
    <h2>{escape(title)}</h2>
    <table>
      <thead>
        <tr>{header_html}</tr>
      </thead>
      <tbody>
        {''.join(body_rows)}
      </tbody>
    </table>
    """


def write_report_html(report: dict[str, Any], output_html: str | Path) -> None:
    """
    Write a human-readable HTML report.
    """
    output_path = Path(output_html)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    metadata = report.get("report_metadata", {})
    metrics = report.get("metrics_summary", {})
    artefact_counts = report.get("artefact_counts", {})
    evidence = report.get("evidence_samples", {})

    verification_metrics = metrics.get("verification_c4", {})
    parse_metrics = metrics.get("parse_check", {})
    scan_metrics = metrics.get("bandit_c0_scan", {})
    triage_metrics = metrics.get("rule_triage_c1", {})
    llm_metrics = metrics.get("llm_triage_c2", {})
    patch_metrics = metrics.get("patch_generation_c3", {})

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>SecurePatch-Py Summary Report</title>
  <style>
    body {{
      font-family: Arial, sans-serif;
      margin: 32px;
      line-height: 1.5;
      color: #222;
      background: #f8f9fb;
    }}
    h1, h2 {{
      color: #1f2937;
    }}
    .card {{
      background: #ffffff;
      border: 1px solid #d0d7de;
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 20px;
    }}
    table {{
      border-collapse: collapse;
      width: 100%;
      margin-bottom: 24px;
      background: #ffffff;
    }}
    th, td {{
      border: 1px solid #d0d7de;
      padding: 8px;
      vertical-align: top;
      text-align: left;
    }}
    th {{
      background: #eaeef2;
    }}
    pre {{
      white-space: pre-wrap;
      margin: 0;
      font-family: Consolas, monospace;
      font-size: 12px;
    }}
    .pipeline {{
      font-weight: bold;
      background: #eef6ff;
      padding: 12px;
      border-radius: 8px;
      border: 1px solid #b6d7ff;
    }}
  </style>
</head>
<body>
  <h1>SecurePatch-Py Summary Report</h1>

  <div class="card">
    <h2>Pipeline</h2>
    <p class="pipeline">
      Prompts → Generated Python files → Parse check → Duplicate detection → Bandit scan
      → Normalized findings → Rule-based triage → LLM triage simulation → Patch selection
      → Patch generation simulation → Verification by re-scanning → Metrics summary
    </p>
  </div>

  <div class="card">
    <h2>Report Metadata</h2>
    <p><strong>Project:</strong> {escape(str(metadata.get("project", "")))}</p>
    <p><strong>Generated at:</strong> {escape(str(metadata.get("generated_at", "")))}</p>
    <p><strong>Results directory:</strong> {escape(str(metadata.get("results_dir", "")))}</p>
  </div>

  <div class="card">
    <h2>Key Results</h2>
    <ul>
      <li><strong>Generated samples:</strong> {escape(str(metrics.get("dataset", {}).get("generated_samples", "")))}</li>
      <li><strong>Parse success rate:</strong> {escape(str(parse_metrics.get("parse_success_rate_percent", "")))}%</li>
      <li><strong>C0 Bandit findings:</strong> {escape(str(scan_metrics.get("total_findings", "")))}</li>
      <li><strong>C1 active for patching:</strong> {escape(str(triage_metrics.get("active_for_patching", "")))}</li>
      <li><strong>C2 LLM valid response rate:</strong> {escape(str(llm_metrics.get("valid_response_rate_percent", "")))}%</li>
      <li><strong>Patch attempts:</strong> {escape(str(patch_metrics.get("total_patch_attempts", "")))}</li>
      <li><strong>Verified patch success rate:</strong> {escape(str(verification_metrics.get("verified_patch_success_rate_percent", "")))}%</li>
      <li><strong>Regression rate:</strong> {escape(str(verification_metrics.get("regression_rate_percent", "")))}%</li>
    </ul>
  </div>

  <div class="card">
    {_html_table_from_dict("Artefact Counts", artefact_counts)}
  </div>

  <div class="card">
    {_html_table_from_dict("Dataset Metrics", metrics.get("dataset", {}))}
    {_html_table_from_dict("Parse Check Metrics", parse_metrics)}
    {_html_table_from_dict("Deduplication Metrics", metrics.get("deduplication", {}))}
    {_html_table_from_dict("Bandit C0 Scan Metrics", scan_metrics)}
    {_html_table_from_dict("Rule Triage C1 Metrics", triage_metrics)}
    {_html_table_from_dict("LLM Triage C2 Metrics", llm_metrics)}
    {_html_table_from_dict("Patch Generation C3 Metrics", patch_metrics)}
    {_html_table_from_dict("Verification C4 Metrics", verification_metrics)}
  </div>

  <div class="card">
    {_html_table_from_rows("Sample Normalized Findings", evidence.get("normalized_findings", []))}
    {_html_table_from_rows("Sample Triaged Findings", evidence.get("triaged_findings", []))}
    {_html_table_from_rows("Sample LLM Triage Results", evidence.get("llm_triage_results", []))}
    {_html_table_from_rows("Sample Patch Candidates", evidence.get("patch_candidates", []))}
    {_html_table_from_rows("Sample Patch Attempts", evidence.get("patch_attempts", []))}
    {_html_table_from_rows("Sample Verification Results", evidence.get("verification_results", []))}
  </div>

  <div class="card">
    <h2>Important Interpretation</h2>
    <p>
      This development report uses deterministic simulated generation, simulated LLM triage,
      and simulated patching. These results prove that the pipeline structure works.
      They should not be presented as final research results from real SecurityEval/SALLM
      benchmark execution or real LLM patching.
    </p>
  </div>
</body>
</html>
"""

    output_path.write_text(html, encoding="utf-8")


def summarize_report_data(report: dict[str, Any]) -> dict[str, int]:
    """
    Summarize the report object for console output.
    """
    artefact_counts = report.get("artefact_counts", {})

    return {
        "normalized_findings": int(artefact_counts.get("normalized_findings", 0)),
        "triaged_findings": int(artefact_counts.get("triaged_findings", 0)),
        "llm_triage_results": int(artefact_counts.get("llm_triage_results", 0)),
        "patch_candidates": int(artefact_counts.get("patch_candidates", 0)),
        "patch_attempts": int(artefact_counts.get("patch_attempts", 0)),
        "verification_results": int(artefact_counts.get("verification_results", 0)),
    }