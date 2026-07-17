import pandas as pd
import streamlit as st

from webapp.ui import render_empty_state, render_section_title, render_hero_with_robot
from webapp.utils import (
    get_results_dir,
    load_csv,
    load_json,
    render_metric_card,
    render_missing_file_warning,
    render_sidebar,
    safe_metric_value,
)


def render_metric_row(items: list[tuple[str, object, str]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        with col:
            render_metric_card(label, value, help_text)


render_sidebar()

render_hero_with_robot(
    title="Results Overview",
    subtitle="High-level execution metrics",
    robot_message="Execution metrics loaded.",
    page_context="results_overview",
)

results_dir = get_results_dir()
metrics = load_json(results_dir / "full_metrics_summary.json")

if not metrics:
    render_missing_file_warning("full_metrics_summary.json")
    st.stop()

render_section_title("Generation and Parsing")
render_metric_row(
    [
        ("Planned Generations", safe_metric_value(metrics, ["planned_generations"]), "Configured generation count."),
        ("Generated Files", safe_metric_value(metrics, ["generated_files"]), "Files produced by generation."),
        ("Parse-Valid Files", safe_metric_value(metrics, ["parse_valid"]), "Files that passed syntax checks."),
        ("Parse-Invalid Files", safe_metric_value(metrics, ["parse_invalid"]), "Files that failed syntax checks."),
    ]
)

render_section_title("Scanning and Triage")
render_metric_row(
    [
        ("Total Findings", safe_metric_value(metrics, ["bandit_total_findings", "total_findings"]), "Normalized scanner findings."),
        ("High Findings", safe_metric_value(metrics, ["bandit_high"]), "High severity Bandit findings."),
        ("Medium Findings", safe_metric_value(metrics, ["bandit_medium"]), "Medium severity Bandit findings."),
        ("Retained Findings", safe_metric_value(metrics, ["retained_findings", "active_for_patching"]), "Findings kept for patching."),
    ]
)

render_section_title("Patching and Verification")
success_rate = safe_metric_value(metrics, ["verified_patch_success_rate_percent"])
render_metric_row(
    [
        ("Patch Attempts", safe_metric_value(metrics, ["patch_attempts"]), "Patch attempts recorded."),
        ("Verified Patches", safe_metric_value(metrics, ["verified_patches"]), "Targets removed after verification."),
        ("Target Remains", safe_metric_value(metrics, ["target_remains"]), "Findings still present after patching."),
        ("Success Rate", f"{success_rate}%" if success_rate != "N/A" else "N/A", "Verified patches as a percentage."),
    ]
)

render_section_title("Data Visualizations", "Charts are rendered only when supporting metrics are present.")
viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    high = safe_metric_value(metrics, ["bandit_high"], 0)
    med = safe_metric_value(metrics, ["bandit_medium"], 0)
    low = safe_metric_value(metrics, ["bandit_low"], 0)

    st.markdown(
        """
        <div class="sp-card">
            <h3>Severity Distribution</h3>
            <p>Bandit findings grouped by severity.</p>
            <div style="height: 2px; margin-top: 8px; position: relative; overflow: hidden; background: rgba(76, 197, 245, 0.05); border-radius: 2px;">
                <div style="position: absolute; top: 0; left: 0; height: 100%; width: 40%; background: linear-gradient(90deg, transparent, rgba(76, 197, 245, 0.35), transparent); animation: spShimmer 2.2s infinite;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if any([high, med, low]):
        df_sev = pd.DataFrame({"Count": [high, med, low]}, index=["High", "Medium", "Low"])
        st.bar_chart(df_sev)
    else:
        render_empty_state("Severity metrics are unavailable.")

with viz_col2:
    verified = safe_metric_value(metrics, ["verified_patches"], 0)
    remains = safe_metric_value(metrics, ["target_remains"], 0)
    regression = safe_metric_value(metrics, ["regressions"], 0)
    invalid = safe_metric_value(metrics, ["invalid_patches"], 0)
    needs_review = safe_metric_value(metrics, ["needs_review"], 0)

    st.markdown(
        """
        <div class="sp-card">
            <h3>Patch Verification Outcomes</h3>
            <p>Verification decisions from the patch evaluation stage.</p>
            <div style="height: 2px; margin-top: 8px; position: relative; overflow: hidden; background: rgba(76, 197, 245, 0.05); border-radius: 2px;">
                <div style="position: absolute; top: 0; left: 0; height: 100%; width: 40%; background: linear-gradient(90deg, transparent, rgba(76, 197, 245, 0.35), transparent); animation: spShimmer 2.2s infinite;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if any([verified, remains, regression, invalid, needs_review]):
        df_out = pd.DataFrame(
            {"Count": [verified, remains, regression, invalid, needs_review]},
            index=["Verified", "Target Remains", "Regression", "Invalid Patch", "Needs Review"],
        )
        st.bar_chart(df_out)
    else:
        render_empty_state("Verification metrics are unavailable.")

triage_df = load_csv(results_dir / "full_rule_triage_results.csv")
if triage_df is None:
    triage_df = load_csv(results_dir / "full_triaged_findings.csv")

llm_df = load_csv(results_dir / "full_llm_triage_results.csv")

if triage_df is not None or llm_df is not None:
    render_section_title("Triage Summary", "Rendered from available triage CSV artefacts.")
    triage_col1, triage_col2 = st.columns(2)
    with triage_col1:
        st.markdown(
            """
            <div class="sp-card">
                <h3>Rule Triage</h3>
                <p>Retained versus filtered findings when supporting columns exist.</p>
                <div style="height: 2px; margin-top: 8px; position: relative; overflow: hidden; background: rgba(76, 197, 245, 0.05); border-radius: 2px;">
                    <div style="position: absolute; top: 0; left: 0; height: 100%; width: 40%; background: linear-gradient(90deg, transparent, rgba(76, 197, 245, 0.35), transparent); animation: spShimmer 2.2s infinite;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if triage_df is not None and "active_for_patching" in triage_df.columns:
            active = int(triage_df["active_for_patching"].sum())
            triage_chart = pd.DataFrame(
                {"Count": [active, len(triage_df) - active]},
                index=["Retained", "Filtered Out"],
            )
            st.bar_chart(triage_chart)
        else:
            render_empty_state("Rule triage active_for_patching data is unavailable.")

    with triage_col2:
        st.markdown(
            """
            <div class="sp-card">
                <h3>LLM Priority</h3>
                <p>Priority distribution when the priority column exists.</p>
                <div style="height: 2px; margin-top: 8px; position: relative; overflow: hidden; background: rgba(76, 197, 245, 0.05); border-radius: 2px;">
                    <div style="position: absolute; top: 0; left: 0; height: 100%; width: 40%; background: linear-gradient(90deg, transparent, rgba(76, 197, 245, 0.35), transparent); animation: spShimmer 2.2s infinite;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if llm_df is not None and "priority" in llm_df.columns:
            st.bar_chart(llm_df["priority"].value_counts())
        else:
            render_empty_state("LLM priority data is unavailable.")

with st.expander("View full raw metrics JSON"):
    st.json(metrics)

st.markdown(
    """
    <div class="sp-callout">
        <p>These metrics reflect the aggregated results from the end-to-end patching pipeline.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
