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
    title="Triage Results",
    subtitle="Rule-based and LLM-assisted filtering",
    robot_message="Triage analysis ready.",
    page_context="triage_results",
)

st.markdown(
    """
    <div class="sp-callout">
        <p>
            Triage reduces scanner noise. Deterministic rules filter known low-priority signals,
            then LLM-assisted triage evaluates remaining findings as decision support.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="sp-callout">
        <p>LLM triage is decision support and does not replace scanner evidence or human review.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

results_dir = get_results_dir()
rule_df = load_csv(results_dir / "full_rule_triage_results.csv")
if rule_df is None:
    rule_df = load_csv(results_dir / "full_triaged_findings.csv")

llm_df = load_csv(results_dir / "full_llm_triage_results.csv")

tab1, tab2 = st.tabs(["Rule-Based Triage", "LLM-Assisted Triage"])

with tab1:
    render_section_title("Rule-Based Triage")
    if rule_df is None:
        render_missing_file_warning("full_rule_triage_results.csv / full_triaged_findings.csv")
    else:
        st.markdown(
            """
            <div class="sp-card">
                <h3>Deterministic Filtering</h3>
                <p>Rules are applied from project configuration, such as minimum severity and ignored test IDs.</p>
                <div style="height: 2px; margin-top: 8px; position: relative; overflow: hidden; background: rgba(76, 197, 245, 0.05); border-radius: 2px;">
                    <div style="position: absolute; top: 0; left: 0; height: 100%; width: 40%; background: linear-gradient(90deg, transparent, rgba(76, 197, 245, 0.35), transparent); animation: spShimmer 2.2s infinite;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if "active_for_patching" in rule_df.columns:
            active = int(rule_df["active_for_patching"].sum())
            c1, c2 = st.columns(2)
            with c1:
                render_metric_card("Retained for Patching", active, "Rows marked active for patching.")
            with c2:
                render_metric_card("Filtered Out", len(rule_df) - active, "Rows not retained for patching.")

        filtered_rule = filter_dataframe(rule_df, ["severity", "test_id", "retain", "is_duplicate", "active_for_patching"])
        st.dataframe(filtered_rule, use_container_width=True, hide_index=True)

with tab2:
    render_section_title("LLM-Assisted Triage")
    if llm_df is None:
        render_missing_file_warning("full_llm_triage_results.csv")
    else:
        st.markdown(
            """
            <div class="sp-card sp-scanner-panel">
                <h3>Semantic Assessment</h3>
                <p>The LLM evaluates source context around a finding to help classify whether it is a true issue.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2)
        with col1:
            if "is_true_issue" in llm_df.columns:
                render_section_title("True vs False Issue Assessment")
                st.bar_chart(llm_df["is_true_issue"].value_counts())
        with col2:
            if "priority" in llm_df.columns:
                render_section_title("LLM Assigned Priority")
                st.bar_chart(llm_df["priority"].value_counts())

        filtered_llm = filter_dataframe(llm_df, ["severity", "test_id", "is_true_issue", "priority", "valid_response"])
        st.dataframe(filtered_llm, use_container_width=True, hide_index=True)

        if "rationale" in filtered_llm.columns:
            st.markdown(
                """
                <div class="sp-callout">
                    <p>Scroll horizontally in the table to inspect the LLM rationale column.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
