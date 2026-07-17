from html import escape

import streamlit as st

from webapp.ui import render_section_title, render_hero_with_robot
from webapp.utils import render_sidebar


def command_panel(title: str, caption: str, code: str, language: str = "bash") -> None:
    st.markdown(
        f"""
        <div class="sp-code-card sp-use-reveal" style="border-bottom-left-radius: 0; border-bottom-right-radius: 0; margin-bottom: 0;">
            <div class="sp-use-panel-top" style="justify-content: space-between; align-items: center;">
                <div style="display: flex; gap: 6px; align-items: center;">
                    <span style="width: 8px; height: 8px; border-radius: 999px; background: #ff5f56; display: inline-block;"></span>
                    <span style="width: 8px; height: 8px; border-radius: 999px; background: #ffbd2e; display: inline-block;"></span>
                    <span style="width: 8px; height: 8px; border-radius: 999px; background: #27c93f; display: inline-block;"></span>
                </div>
                <span class="sp-use-panel-label" style="font-family: 'JetBrains Mono', monospace; color: #4cc5f5; font-size: 0.68rem; letter-spacing: 0.05em;">Console (CLI)</span>
            </div>
            <h3 style="margin-top: 0.4rem;">{escape(title)}</h3>
            <p>{escape(caption)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.code(code.strip(), language=language)


def render_flow_card(number: str, title: str, caption: str) -> None:
    st.markdown(
        f"""
        <div class="sp-card sp-use-flow-card sp-use-reveal">
            <span class="sp-use-step">{escape(number)}</span>
            <h3>{escape(title)}</h3>
            <p>{escape(caption)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


render_sidebar()

st.markdown(
    """
    <style>
        .sp-use-reveal {
            animation: spUseRise 720ms cubic-bezier(.2,.8,.2,1) both;
        }

        .sp-use-hero-strip {
            position: relative;
            overflow: hidden;
            margin: 0 0 1.1rem;
            padding: 1rem;
            border-radius: 20px;
            border: 1px solid rgba(76, 197, 245, 0.20) !important;
            background: linear-gradient(140deg, rgba(72, 90, 128, 0.5), rgba(52, 66, 100, 0.42)) !important;
            box-shadow: 0 16px 38px rgba(10, 16, 30, 0.30) !important;
            backdrop-filter: blur(25px);
            -webkit-backdrop-filter: blur(25px);
        }

        .sp-use-hero-strip,
        .sp-use-flow-card,
        .sp-code-card,
        .sp-use-output-card {
            max-width: 100%;
        }

        .sp-use-strip-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.75rem;
        }

        .sp-use-strip-item {
            position: relative;
            min-height: 92px;
            padding: 0.85rem;
            border-radius: 14px;
            background: rgba(60, 76, 112, 0.57) !important;
            border: 1px solid rgba(76, 197, 245, 0.16) !important;
        }

        .sp-use-strip-item::after {
            content: "";
            position: absolute;
            top: 50%;
            right: -0.75rem;
            width: 0.75rem;
            height: 2px;
            background: linear-gradient(90deg, rgba(76, 197, 245, 0.35), transparent);
        }

        .sp-use-strip-item:last-child::after {
            display: none;
        }

        .sp-use-strip-item strong {
            display: block;
            color: #f8fafc;
            font-size: 0.94rem;
            margin-bottom: 0.28rem;
        }

        .sp-use-strip-item span {
            display: block;
            color: #b3c0d6;
            font-size: 0.80rem;
            line-height: 1.35;
        }

        .sp-use-scan {
            position: absolute;
            left: 1rem;
            right: 1rem;
            bottom: 0;
            height: 2px;
            overflow: hidden;
            background: rgba(76, 197, 245, 0.08);
        }

        .sp-use-scan::before {
            content: "";
            display: block;
            width: 34%;
            height: 100%;
            background: linear-gradient(90deg, transparent, #4d8dff, transparent);
            animation: spUseScan 3.4s ease-in-out infinite;
        }

        .sp-use-flow-card {
            min-height: 142px;
        }

        .sp-use-step {
            display: inline-flex;
            width: 2.0rem;
            height: 2.0rem;
            align-items: center;
            justify-content: center;
            border-radius: 8px;
            color: #4cc5f5;
            background: rgba(76, 197, 245, 0.08);
            border: 1px solid rgba(76, 197, 245, 0.15);
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.8rem;
            margin-bottom: 0.8rem;
        }

        .sp-use-panel-top {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            margin-bottom: 0.7rem;
        }

        .sp-use-terminal-dot {
            width: 8px;
            height: 8px;
            border-radius: 999px;
            background: #10b981;
            box-shadow: 0 0 8px #10b981;
        }

        .sp-use-panel-label {
            color: #4cc5f5;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        .sp-use-output-card {
            min-height: 102px;
        }

        @keyframes spUseRise {
            from { opacity: 0; transform: translateY(18px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes spUseScan {
            from { transform: translateX(-120%); }
            to { transform: translateX(310%); }
        }

        @supports (animation-timeline: view()) {
            .sp-use-reveal {
                animation-name: spUseRise;
                animation-timeline: view();
                animation-range: entry 0% cover 24%;
            }
        }

        @media (max-width: 900px) {
            .sp-use-strip-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .sp-use-strip-item::after {
                display: none;
            }
        }

        @media (max-width: 620px) {
            .sp-use-strip-grid {
                grid-template-columns: 1fr;
            }
        }

        @media (prefers-reduced-motion: reduce) {
            .sp-use-reveal,
            .sp-use-scan::before {
                animation: none !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

render_hero_with_robot(
    title="How To Use",
    subtitle="Run the CLI pipeline, then view the generated audit artefacts",
    description="SecurePatch-Py is CLI-first. The dashboard is a read-only audit layer that displays artefacts already generated by the command sequence below.",
    robot_message="CLI workflow guidance loaded.",
    page_context="how_to_use",
)

st.markdown(
    """
    <div class="sp-callout sp-use-reveal">
        <p>
            SecurePatch-Py is CLI-first. The dashboard is a read-only audit layer that displays
            artefacts already generated by the command sequence below.
        </p>
    </div>


    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="sp-use-hero-strip sp-use-reveal">
        <div class="sp-use-strip-grid">
            <div class="sp-use-strip-item"><strong>Prepare</strong><span>Create the environment and install requirements.</span></div>
            <div class="sp-use-strip-item"><strong>Run CLI</strong><span>Generate, scan, triage, patch, verify, and report.</span></div>
            <div class="sp-use-strip-item"><strong>Open dashboard</strong><span>Inspect existing JSON, CSV, and HTML artefacts.</span></div>
            <div class="sp-use-strip-item"><strong>Review</strong><span>Treat scanner-verified patches as evidence for human review.</span></div>
        </div>
        <div class="sp-use-scan"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

render_section_title("Workflow At A Glance", "The dashboard does not run these stages; it only visualises their outputs.")
flow_cols = st.columns(4)
flow_cards = [
    ("01", "Environment setup", "Create the Python environment and install dependencies."),
    ("02", "CLI execution", "Run the real SecurePatch-Py commands in sequence."),
    ("03", "Artefact review", "Load existing result files into the Streamlit dashboard."),
    ("04", "Human decision", "Use the dashboard to support audit and review."),
]
for col, card in zip(flow_cols, flow_cards):
    with col:
        render_flow_card(*card)

render_section_title("Environment Setup")
command_panel(
    "Create Environment",
    "Create an environment and install the project requirements.",
    """
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate

# Install requirements
pip install -r requirements.txt
""",
)

render_section_title("Running The CLI Pipeline", "These command names exist in securepatch/cli.py and generate artefacts outside the dashboard.")
command_panel(
    "Development Pipeline Commands",
    "Run these commands sequentially when generating fresh development artefacts for the dashboard.",
    """
# 1. Configuration and prompt loading
python -m securepatch.cli show-config
python -m securepatch.cli load-prompts

# 2. Development generation and preliminary checks
python -m securepatch.cli generate-dev
python -m securepatch.cli parse-check
python -m securepatch.cli deduplicate

# 3. Scanning and triage
python -m securepatch.cli scan-bandit
python -m securepatch.cli normalize-bandit
python -m securepatch.cli triage-rules
python -m securepatch.cli triage-llm-dev

# 4. Patching and verification
python -m securepatch.cli select-patch-candidates
python -m securepatch.cli patch-dev
python -m securepatch.cli verify-patches

# 5. Metrics and reporting
python -m securepatch.cli summarize-metrics
python -m securepatch.cli generate-report
""",
)

render_section_title("Viewing The Dashboard")
command_panel(
    "Launch Streamlit",
    "Launch the read-only audit dashboard after artefacts exist.",
    """
streamlit run webapp/app.py

# Equivalent module form if the console script is unavailable:
python -m streamlit run webapp/app.py
""",
)

st.markdown(
    """
    <div class="sp-callout sp-use-reveal">
        <p>
            <strong>Note.</strong> The <code>-dev</code> commands use local deterministic files for
            testing. Replace them with corresponding real/full run commands only when that is the
            intended experiment path.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

render_section_title("Expected Outputs", "The dashboard displays existing files from the active results directory when they are present.")
files = [
    "full_metrics_summary.json",
    "full_summary_report.json",
    "full_normalized_findings.csv",
    "full_rule_triage_results.csv",
    "full_llm_triage_results.csv",
    "full_patch_candidates.csv",
    "full_verification_results.csv",
    "full_summary_report.html",
]

cols = st.columns(2)
for index, file_name in enumerate(files):
    with cols[index % 2]:
        suffix = file_name.rsplit(".", 1)[-1].upper()
        st.markdown(
            f"""
            <div class="sp-card sp-use-output-card sp-use-reveal">
                <div class="sp-badge-row" style="margin-top: 0; margin-bottom: 0.65rem;">
                    <span class="sp-file-badge">{escape(suffix)}</span>
                    <span class="sp-status-pill">Expected artefact</span>
                </div>
                <h3>{escape(file_name)}</h3>
                <p>Expected in <code>results/runs/</code> when generated by the CLI pipeline.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
