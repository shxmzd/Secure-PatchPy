import streamlit as st

from webapp.ui import render_section_title, render_hero_with_robot
from webapp.utils import (
    filter_dataframe,
    get_results_dir,
    load_csv,
    render_metric_card,
    render_missing_file_warning,
    render_sidebar,
)


render_sidebar()

render_hero_with_robot(
    title="Scanner Findings",
    subtitle="Raw normalized SAST results",
    robot_message="Finding explorer active.",
    page_context="scanner_findings",
)

st.markdown(
    """
    <div class="sp-callout">
        <p>
            This table displays raw security findings produced by the scanner after normalization.
            Triage filtering has not been applied on this page.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

results_dir = get_results_dir()
df = load_csv(results_dir / "full_normalized_findings.csv")

if df is None:
    render_missing_file_warning("full_normalized_findings.csv")
    st.stop()

summary_cols = st.columns(4)
with summary_cols[0]:
    render_metric_card("Total Findings", len(df), "Rows in normalized findings.")
with summary_cols[1]:
    high_count = int((df["severity"].astype(str).str.upper() == "HIGH").sum()) if "severity" in df.columns else "N/A"
    render_metric_card("High", high_count, "High severity findings.")
with summary_cols[2]:
    medium_count = int((df["severity"].astype(str).str.upper() == "MEDIUM").sum()) if "severity" in df.columns else "N/A"
    render_metric_card("Medium", medium_count, "Medium severity findings.")
with summary_cols[3]:
    rule_count = df["test_id"].nunique() if "test_id" in df.columns else "N/A"
    render_metric_card("Unique Rule IDs", rule_count, "Distinct scanner test IDs.")

render_section_title("Finding Explorer", "Filters are based only on columns present in the loaded findings CSV.")
st.markdown(
    """
    <div class="sp-card sp-scanner-panel">
        <h3>Filter Panel</h3>
        <p>Use the available controls below to narrow the normalized findings table.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
filter_cols = ["severity", "rule_id", "test_id", "cwe", "confidence"]
filtered_df = filter_dataframe(df, filter_cols)

st.markdown(
    f"""
    <div class="sp-card">
        <h3>Filtered Findings</h3>
        <p>Showing {len(filtered_df):,} of {len(df):,} total findings.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.dataframe(filtered_df, use_container_width=True, hide_index=True)

if "test_id" in df.columns:
    render_section_title("Top Rule IDs Triggered")
    top_rules = df["test_id"].value_counts().head(10)
    st.bar_chart(top_rules)

st.caption("Data source: `full_normalized_findings.csv`")
