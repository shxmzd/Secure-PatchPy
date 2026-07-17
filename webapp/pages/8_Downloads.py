import streamlit as st
from html import escape

from webapp.ui import render_section_title, render_hero_with_robot
from webapp.utils import (
    get_results_dir,
    render_download_button,
    render_sidebar,
)


def download_card(path, button_label: str, title: str, description: str) -> None:
    file_type = path.suffix.replace(".", "").upper() or "FILE"
    available = path.is_file()
    status_tone = "success" if available else "warn"
    status = "Available" if available else "Missing"
    icon = "📁" if file_type in ("JSON", "CSV", "HTML") else "📄"
    
    st.markdown(
        f"""
        <div class="sp-download-card" style="padding-bottom: 1.0rem;">
            <div class="sp-badge-row" style="margin-top: 0; margin-bottom: 0.6rem; justify-content: space-between; align-items: center; width: 100%;">
                <span class="sp-file-badge">{escape(file_type)}</span>
                <span class="sp-status-pill {status_tone}">{status}</span>
            </div>
            <h3 style="display: flex; align-items: center; gap: 0.5rem; margin-top: 0.4rem; margin-bottom: 0.35rem;">
                <span style="font-size: 1.1rem; line-height: 1;">{icon}</span>
                <span>{escape(title)}</span>
            </h3>
            <p style="margin-bottom: 0.4rem; min-height: 2.0rem;">{escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_download_button(path, button_label)


render_sidebar()

render_hero_with_robot(
    title="Downloads",
    subtitle="Export pipeline artefacts",
    robot_message="Artefacts ready for export.",
    page_context="downloads",
)

st.markdown(
    """
    <div class="sp-callout">
        <p>
            Download generated artefacts and reports from the active pipeline run. Buttons only
            appear when the corresponding file exists in the results directory.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

results_dir = get_results_dir()

col1, col2 = st.columns(2)

with col1:
    render_section_title("Summary Reports")
    download_card(
        results_dir / "full_summary_report.html",
        "Download HTML Report",
        "HTML Report",
        "Human-readable formatted report.",
    )
    download_card(
        results_dir / "full_summary_report.json",
        "Download Full Summary JSON",
        "Full Summary JSON",
        "Complete run summary with all metrics and decisions.",
    )
    download_card(
        results_dir / "full_metrics_summary.json",
        "Download Metrics JSON",
        "Metrics JSON",
        "High-level execution metrics.",
    )

with col2:
    render_section_title("Detailed Datasets")
    download_card(
        results_dir / "full_normalized_findings.csv",
        "Download Findings CSV",
        "Findings CSV",
        "Normalized raw scanner results.",
    )

    triage_path = results_dir / "full_rule_triage_results.csv"
    if not triage_path.is_file():
        triage_path = results_dir / "full_triaged_findings.csv"
    download_card(
        triage_path,
        "Download Rule Triage CSV",
        "Rule Triage CSV",
        "Rule-based deterministic triage results.",
    )

    download_card(
        results_dir / "full_llm_triage_results.csv",
        "Download LLM Triage CSV",
        "LLM Triage CSV",
        "LLM semantic evaluation of findings.",
    )
    download_card(
        results_dir / "full_patch_candidates.csv",
        "Download Patch Candidates CSV",
        "Patch Candidates CSV",
        "Findings selected for patch generation.",
    )
    download_card(
        results_dir / "full_verification_results.csv",
        "Download Verification CSV",
        "Verification CSV",
        "Before/after verification decisions.",
    )

st.markdown(
    """
    <div class="sp-callout">
        <p>If a button is not visible, the corresponding artefact does not exist in the active results directory.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
