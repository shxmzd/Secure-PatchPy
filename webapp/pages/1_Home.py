from __future__ import annotations

from html import escape
from typing import Any

import streamlit as st

from webapp.ui import render_section_title, render_hero_with_robot
from webapp.utils import get_results_dir, load_json, render_sidebar, safe_metric_value


def format_kpi_value(value: Any) -> str:
    """Format KPI values without inventing unavailable data."""
    if value in (None, "", "N/A"):
        return "N/A"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.2f}".rstrip("0").rstrip(".")
    return escape(str(value))


def render_kpi_card(label: str, value: Any, subtext: str) -> None:
    l_lower = label.lower()
    tone = "default"
    if "verified" in l_lower:
        tone = "success"
    elif "findings" in l_lower:
        tone = "danger" if "bandit" in l_lower else "warn"
    elif "parse-valid" in l_lower:
        tone = "purple"
    elif "attempts" in l_lower:
        tone = "default"

    tone_class = f" {tone}" if tone != "default" else ""
    st.markdown(
        f"""
        <div class="sp-kpi-card{tone_class} sp-home-reveal">
            <div>
                <div class="sp-kpi-label">{escape(label)}</div>
                <div class="sp-kpi-value">{format_kpi_value(value)}</div>
            </div>
            <div class="sp-kpi-subtext">{escape(subtext)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_text_card(title: str, text: str) -> None:
    st.markdown(
        f"""
        <div class="sp-card sp-home-reveal">
            <h3>{escape(title)}</h3>
            <p>{escape(text)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_workflow_card(number: str, icon: str, title: str, text: str) -> None:
    st.markdown(
        f"""
        <div class="sp-workflow-card sp-home-reveal">
            <div class="sp-workflow-top">
                <span class="sp-workflow-number">{escape(number)}</span>
                <span class="sp-workflow-icon">{escape(icon)}</span>
            </div>
            <div>
                <h3>{escape(title)}</h3>
                <p>{escape(text)}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_action_card(title: str, text: str, page: str) -> None:
    st.markdown(
        f"""
        <div class="sp-action-card sp-home-action sp-home-reveal">
            <div class="sp-action-top">
                <span class="sp-action-dot"></span>
                <span class="sp-action-label">Report view</span>
            </div>
            <h3>{escape(title)}</h3>
            <p>{escape(text)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link(page, label=f"Open {title}", icon=":material/arrow_forward:")


render_sidebar()

st.markdown(
    """
    <style>
        .sp-home-reveal {
            animation: spHomeRise 700ms cubic-bezier(.2,.8,.2,1) both;
        }

        .sp-home-signal {
            position: relative;
            overflow: hidden;
            margin: 0 0 1rem;
            border-radius: 20px;
            border: 1px solid rgba(76, 197, 245, 0.20);
            background: linear-gradient(140deg, rgba(60, 76, 112, 0.74), rgba(60, 76, 112, 0.52)) !important;
            box-shadow: 0 12px 30px rgba(8, 13, 26, 0.30) !important;
            backdrop-filter: blur(25px);
            -webkit-backdrop-filter: blur(25px);
        }

        /* Live status ticker */
        .sp-ticker {
            display: flex; align-items: center; gap: 14px;
            margin: 0 0 1.5rem; padding: 11px 16px;
            border-radius: 14px; overflow: hidden;
            border: 1px solid rgba(76, 197, 245, 0.24);
            background: linear-gradient(140deg, rgba(72, 90, 128, 0.5), rgba(52, 66, 100, 0.42));
            font-family: 'JetBrains Mono', monospace; font-size: 0.78rem;
        }
        .sp-ticker .sp-live { display: flex; align-items: center; gap: 8px; color: #34d399; font-weight: 500; white-space: nowrap; }
        .sp-ticker .sp-live::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: #34d399; box-shadow: 0 0 10px #34d399; animation: spBadgePulse 2.2s infinite; }
        .sp-ticker .sp-track { flex: 1; overflow: hidden; white-space: nowrap; -webkit-mask: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent); mask: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent); }
        .sp-ticker .sp-move { display: inline-block; animation: spMarq 28s linear infinite; }
        .sp-ticker .sp-move span { margin: 0 26px; color: #b3c0d6; }
        .sp-ticker .sp-move b { color: #dbe6fb; font-weight: 500; }
        .sp-ticker .sp-move .g { color: #34d399; } .sp-ticker .sp-move .a { color: #fbbf24; } .sp-ticker .sp-move .p { color: #a78bfa; }
        @keyframes spMarq { to { transform: translateX(-50%); } }
        @media (prefers-reduced-motion: reduce) { .sp-ticker .sp-move { animation: none !important; } }

        .sp-action-card {
            min-height: 164px;
            margin-bottom: 0.8rem;
        }

        .sp-action-top {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            margin-bottom: 0.7rem;
        }

        .sp-action-dot {
            width: 10px;
            height: 10px;
            border-radius: 999px;
            background: #4d8dff;
            box-shadow: 0 0 8px #4d8dff;
        }

        .sp-action-label {
            color: #4cc5f5;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        div[data-testid="stPageLink"] {
            margin-top: 0.05rem;
            margin-bottom: 0.9rem;
        }

        div[data-testid="stPageLink"] a {
            width: 100%;
            min-height: 42px;
            justify-content: center;
        }

        @keyframes spHomeRise {
            from { opacity: 0; transform: translateY(18px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @media (prefers-reduced-motion: reduce) {
            .sp-home-reveal {
                animation: none !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

results_dir = get_results_dir()
metrics = load_json(results_dir / "full_metrics_summary.json") or {}

render_hero_with_robot(
    title="SecurePatch-Py",
    subtitle="Scanner-Verified LLM-Assisted Python Patching",
    description="A CLI-first security pipeline that scans AI-generated Python code, triages scanner findings, generates candidate patches, and verifies them through re-scanning.",
    badges=["Read-only dashboard", "CLI-driven pipeline", "Bandit baseline", "Local LLM supported"],
    robot_message="SecurePatch-Py dashboard online.",
    page_context="home",
)

# Live system status strip
from webapp.ui import ARTIFACTS
available_count = sum(1 for file_name, _ in ARTIFACTS if (results_dir / file_name).is_file())

ws = escape(str(results_dir))
_seg = (
    f'<span>WORKSPACE <b>{ws}</b></span>'
    f'<span>ARTEFACTS <span class="g">{available_count} / {len(ARTIFACTS)} connected</span></span>'
    f'<span>BASELINE SAST <span class="a">Bandit</span></span>'
    f'<span>ENGINE MODE <span class="p">Read-Only</span></span>'
)
st.markdown(
    f"""
    <div class="sp-ticker sp-home-reveal">
        <span class="sp-live">LIVE</span>
        <div class="sp-track"><div class="sp-move">{_seg}{_seg}</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not metrics:
    st.warning("Metrics summary is unavailable. KPI cards show N/A until `full_metrics_summary.json` is present.")

kpis = [
    ("Generated files", ["generated_files"], "Python files produced by the generation stage."),
    ("Parse-valid files", ["parse_valid"], "Generated files that passed Python syntax checks."),
    ("Bandit findings", ["bandit_total_findings", "total_findings"], "Normalized scanner findings recorded by the pipeline."),
    ("Retained findings", ["retained_findings", "active_for_patching"], "Findings kept after rule-based filtering."),
    ("Patch attempts", ["patch_attempts"], "Candidate fixes attempted by the patching stage."),
    ("Verified patches", ["verified_patches"], "Patches whose target scanner finding was removed."),
]

render_section_title("Pipeline Snapshot", "Live cards use only the metrics available in the current results artefacts.")
for row in range(0, len(kpis), 3):
    cols = st.columns(3)
    for col, (label, keys, subtext) in zip(cols, kpis[row : row + 3]):
        with col:
            render_kpi_card(label, safe_metric_value(metrics, keys), subtext)

render_section_title("Problem vs Solution")
problem_col, solution_col = st.columns(2)
with problem_col:
    render_text_card(
        "The Problem",
        "LLM-generated code and LLM-generated fixes can contain security weaknesses, while SAST tools can produce noisy warnings. Accepting AI patches without verification can leave vulnerabilities unresolved or introduce new risks.",
    )
with solution_col:
    render_text_card(
        "The Solution",
        "SecurePatch-Py separates scanning, triage, patching, verification, and reporting into an auditable workflow. Candidate patches are re-scanned before being reported as scanner-verified.",
    )

render_section_title("Core Workflow", "A compact scanner-to-verification signal path for the read-only dashboard.")

svg_diagram = """
<svg viewBox="0 0 800 120" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" style="background: transparent; overflow: visible;">
  <defs>
    <!-- Linear gradients -->
    <linearGradient id="grad-blue" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4d8dff" />
      <stop offset="100%" stop-color="#1d4ed8" />
    </linearGradient>
    <linearGradient id="grad-teal" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#14b8a6" />
      <stop offset="100%" stop-color="#0f766e" />
    </linearGradient>
    <linearGradient id="grad-amber" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f59e0b" />
      <stop offset="100%" stop-color="#b45309" />
    </linearGradient>
    <linearGradient id="grad-purple" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#a78bfa" />
      <stop offset="100%" stop-color="#6d28d9" />
    </linearGradient>
    <linearGradient id="grad-green" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#047857" />
    </linearGradient>
  </defs>

  <!-- Connectors with animation -->
  <path d="M110,60 L180,60" stroke="rgba(76, 197, 245, 0.12)" stroke-width="3" fill="none" />
  <path d="M110,60 L180,60" stroke="#4d8dff" stroke-width="2.5" fill="none" stroke-dasharray="8 12" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="1.5s" repeatCount="indefinite" />
  </path>
  
  <path d="M270,60 L340,60" stroke="rgba(76, 197, 245, 0.12)" stroke-width="3" fill="none" />
  <path d="M270,60 L340,60" stroke="#14b8a6" stroke-width="2.5" fill="none" stroke-dasharray="8 12" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="1.5s" repeatCount="indefinite" />
  </path>

  <path d="M430,60 L500,60" stroke="rgba(76, 197, 245, 0.12)" stroke-width="3" fill="none" />
  <path d="M430,60 L500,60" stroke="#f59e0b" stroke-width="2.5" fill="none" stroke-dasharray="8 12" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="1.5s" repeatCount="indefinite" />
  </path>

  <path d="M590,60 L660,60" stroke="rgba(76, 197, 245, 0.12)" stroke-width="3" fill="none" />
  <path d="M590,60 L660,60" stroke="#a78bfa" stroke-width="2.5" fill="none" stroke-dasharray="8 12" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="1.5s" repeatCount="indefinite" />
  </path>

  <!-- Nodes -->
  <g transform="translate(10, 25)">
    <rect width="100" height="70" rx="10" fill="#33445f" stroke="url(#grad-blue)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(59, 130, 246, 0.25));" />
    <text x="50" y="32" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="800" text-anchor="middle">01. SCAN</text>
    <text x="50" y="50" fill="#b3c0d6" font-family="'JetBrains Mono', monospace" font-size="8" text-anchor="middle">Static Analysis</text>
  </g>

  <g transform="translate(180, 25)">
    <rect width="90" height="70" rx="10" fill="#33445f" stroke="url(#grad-teal)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(20, 184, 166, 0.25));" />
    <text x="45" y="32" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="800" text-anchor="middle">02. TRIAGE</text>
    <text x="45" y="50" fill="#b3c0d6" font-family="'JetBrains Mono', monospace" font-size="8" text-anchor="middle">Rules &amp; LLM</text>
  </g>

  <g transform="translate(340, 25)">
    <rect width="90" height="70" rx="10" fill="#33445f" stroke="url(#grad-amber)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(245, 158, 11, 0.25));" />
    <text x="45" y="32" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="800" text-anchor="middle">03. PATCH</text>
    <text x="45" y="50" fill="#b3c0d6" font-family="'JetBrains Mono', monospace" font-size="8" text-anchor="middle">LLM Fixes</text>
  </g>

  <g transform="translate(500, 25)">
    <rect width="90" height="70" rx="10" fill="#33445f" stroke="url(#grad-purple)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(139, 92, 246, 0.25));" />
    <text x="45" y="32" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="800" text-anchor="middle">04. VERIFY</text>
    <text x="45" y="50" fill="#b3c0d6" font-family="'JetBrains Mono', monospace" font-size="8" text-anchor="middle">Re-Scan Delta</text>
  </g>

  <g transform="translate(660, 25)">
    <rect width="100" height="70" rx="10" fill="#33445f" stroke="url(#grad-green)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(16, 185, 129, 0.25));" />
    <text x="50" y="32" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="800" text-anchor="middle">05. EVIDENCE</text>
    <text x="50" y="50" fill="#b3c0d6" font-family="'JetBrains Mono', monospace" font-size="8" text-anchor="middle">Audit Report</text>
  </g>
</svg>
"""

st.markdown(
    f"""
    <div class="sp-home-signal sp-home-reveal" style="padding: 1.5rem 1rem; text-align: center; margin-bottom: 1.5rem;">
        {svg_diagram}
    </div>
    """,
    unsafe_allow_html=True,
)

workflow_cols = st.columns(4)
workflow_cards = [
    (
        "01",
        "SCAN",
        "Static Scanning",
        "Bandit scans generated Python files and records structured findings.",
    ),
    (
        "02",
        "TRIAGE",
        "False-Positive Triage",
        "Rule-based and LLM-assisted triage reduce warning noise and prioritize relevant issues.",
    ),
    (
        "03",
        "PATCH",
        "LLM-Assisted Patching",
        "Selected findings are passed to a local LLM to generate candidate patches.",
    ),
    (
        "04",
        "VERIFY",
        "Post-Patch Verification",
        "Patched files are parse-checked and re-scanned before decisions are recorded.",
    ),
]
for col, card in zip(workflow_cols, workflow_cards):
    with col:
        render_workflow_card(*card)

render_section_title("Explore The Report", "Jump into the existing report views without running any pipeline step.")
action_cols = st.columns(4)
actions = [
    (
        "Results Overview",
        "Review aggregate metrics, severity distribution, and verification outcomes.",
        "pages/4_Results_Overview.py",
    ),
    (
        "Scanner Findings",
        "Inspect normalized Bandit findings with page-level filtering.",
        "pages/5_Scanner_Findings.py",
    ),
    (
        "Patch Verification",
        "Audit candidate patch decisions and before/after verification records.",
        "pages/7_Patch_Verification.py",
    ),
    (
        "Downloads",
        "Access available JSON, CSV, and HTML report artefacts.",
        "pages/8_Downloads.py",
    ),
]
for col, action in zip(action_cols, actions):
    with col:
        render_action_card(*action)

st.markdown(
    """
    <div class="sp-callout">
        <p>
            <strong>Safety note.</strong> SecurePatch-Py does not prove that code is fully secure.
            A verified patch means the configured scanner target was removed under the current
            verification logic and should still be reviewed by a human.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

