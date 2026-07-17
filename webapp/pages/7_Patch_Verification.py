import streamlit as st

from webapp.ui import render_section_title, render_hero_with_robot
from webapp.utils import (
    filter_dataframe,
    get_results_dir,
    load_csv,
    render_metric_card,
    render_missing_file_warning,
    render_sidebar,
    render_status_badge,
)


render_sidebar()

render_hero_with_robot(
    title="Patch Verification",
    subtitle="Assessing LLM patch effectiveness",
    robot_message="Verification engine active.",
    page_context="patch_verification",
)

st.markdown(
    """
    <div class="sp-callout">
        <p>
            After LLM patches are generated, they are parse-checked and re-scanned. A verified
            status means the target scanner finding was removed under the configured verification
            conditions; it does not prove complete security or functional correctness.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

results_dir = get_results_dir()
candidates_df = load_csv(results_dir / "full_patch_candidates.csv")
verification_df = load_csv(results_dir / "full_verification_results.csv")

tab1, tab2 = st.tabs(["Verification Results", "Patch Candidates"])

with tab1:
    render_section_title("Verification Outcomes")

    if verification_df is None:
        render_missing_file_warning("full_verification_results.csv")
    else:
        decision_col = "decision" if "decision" in verification_df.columns else "status" if "status" in verification_df.columns else None

        if decision_col:
            counts = verification_df[decision_col].value_counts().to_dict()
            status_meta = [
                ("Verified", "Verified", "Target scanner finding removed."),
                ("Target remains", "Target Remains", "Original finding still appears."),
                ("Regression", "Regression", "New equal or higher severity issue."),
                ("Invalid patch", "Invalid Patch", "Patch could not be scanned."),
                ("Needs review", "Needs Review", "Manual review is required."),
            ]
            present = [(key, label, caption) for key, label, caption in status_meta if key in counts]
            if present:
                cols = st.columns(min(len(present), 5))
                for col, (key, label, caption) in zip(cols, present):
                    with col:
                        render_metric_card(label, counts.get(key, 0), caption)

        render_section_title("Verification Flow")
        svg_verif_diagram = """
<svg viewBox="0 0 800 130" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" style="background: transparent; overflow: visible;">
  <defs>
    <!-- Linear Gradients for states -->
    <linearGradient id="grad-finding" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ef4444" />
      <stop offset="100%" stop-color="#b91c1c" />
    </linearGradient>
    <linearGradient id="grad-patch" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4d8dff" />
      <stop offset="100%" stop-color="#1d4ed8" />
    </linearGradient>
    <linearGradient id="grad-parse" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#a78bfa" />
      <stop offset="100%" stop-color="#6d28d9" />
    </linearGradient>
    <linearGradient id="grad-rescan" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#14b8a6" />
      <stop offset="100%" stop-color="#0f766e" />
    </linearGradient>
    <linearGradient id="grad-decision" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#047857" />
    </linearGradient>
  </defs>

  <!-- Connectors with animation -->
  <path d="M125,65 L185,65" stroke="rgba(239, 68, 68, 0.12)" stroke-width="3" fill="none" />
  <path d="M125,65 L185,65" stroke="#ef4444" stroke-width="2" fill="none" stroke-dasharray="6 10" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="2s" repeatCount="indefinite" />
  </path>
  
  <path d="M285,65 L345,65" stroke="rgba(59, 130, 246, 0.12)" stroke-width="3" fill="none" />
  <path d="M285,65 L345,65" stroke="#4d8dff" stroke-width="2" fill="none" stroke-dasharray="6 10" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="2s" repeatCount="indefinite" />
  </path>

  <path d="M445,65 L505,65" stroke="rgba(139, 92, 246, 0.12)" stroke-width="3" fill="none" />
  <path d="M445,65 L505,65" stroke="#a78bfa" stroke-width="2" fill="none" stroke-dasharray="6 10" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="2s" repeatCount="indefinite" />
  </path>

  <path d="M605,65 L665,65" stroke="rgba(16, 185, 129, 0.12)" stroke-width="3" fill="none" />
  <path d="M605,65 L665,65" stroke="#10b981" stroke-width="2" fill="none" stroke-dasharray="6 10" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="100;0" dur="2s" repeatCount="indefinite" />
  </path>

  <!-- Nodes -->
  <g transform="translate(10, 25)">
    <rect width="115" height="80" rx="12" fill="#33445f" stroke="url(#grad-finding)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(239, 68, 68, 0.2));" />
    <text x="57.5" y="30" fill="#ef4444" font-family="'JetBrains Mono', monospace" font-size="9" font-weight="700" text-anchor="middle">[01. TARGET]</text>
    <text x="57.5" y="48" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="700" text-anchor="middle">Original Finding</text>
    <text x="57.5" y="63" fill="#b3c0d6" font-family="'Space Grotesk', sans-serif" font-size="8" text-anchor="middle">SAST warning active</text>
  </g>

  <g transform="translate(185, 25)">
    <rect width="100" height="80" rx="12" fill="#33445f" stroke="url(#grad-patch)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(59, 130, 246, 0.2));" />
    <text x="50" y="30" fill="#4d8dff" font-family="'JetBrains Mono', monospace" font-size="9" font-weight="700" text-anchor="middle">[02. REPAIR]</text>
    <text x="50" y="48" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="700" text-anchor="middle">LLM Patch</text>
    <text x="50" y="63" fill="#b3c0d6" font-family="'Space Grotesk', sans-serif" font-size="8" text-anchor="middle">Fix candidate built</text>
  </g>

  <g transform="translate(345, 25)">
    <rect width="100" height="80" rx="12" fill="#33445f" stroke="url(#grad-parse)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(139, 92, 246, 0.2));" />
    <text x="50" y="30" fill="#a78bfa" font-family="'JetBrains Mono', monospace" font-size="9" font-weight="700" text-anchor="middle">[03. COMPILE]</text>
    <text x="50" y="48" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="700" text-anchor="middle">Parse Check</text>
    <text x="50" y="63" fill="#b3c0d6" font-family="'Space Grotesk', sans-serif" font-size="8" text-anchor="middle">Syntax validated</text>
  </g>

  <g transform="translate(505, 25)">
    <rect width="100" height="80" rx="12" fill="#33445f" stroke="url(#grad-rescan)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(20, 184, 166, 0.2));" />
    <text x="50" y="30" fill="#14b8a6" font-family="'JetBrains Mono', monospace" font-size="9" font-weight="700" text-anchor="middle">[04. AUDIT]</text>
    <text x="50" y="48" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="700" text-anchor="middle">Re-Scan</text>
    <text x="50" y="63" fill="#b3c0d6" font-family="'Space Grotesk', sans-serif" font-size="8" text-anchor="middle">Bandit verification</text>
  </g>

  <g transform="translate(665, 25)">
    <rect width="125" height="80" rx="12" fill="#33445f" stroke="url(#grad-decision)" stroke-width="1.5" style="filter: drop-shadow(0 0 4px rgba(16, 185, 129, 0.2));" />
    <text x="62.5" y="30" fill="#10b981" font-family="'JetBrains Mono', monospace" font-size="9" font-weight="700" text-anchor="middle">[05. DECISION]</text>
    <text x="62.5" y="48" fill="#f8fafc" font-family="'Space Grotesk', sans-serif" font-size="11" font-weight="700" text-anchor="middle">Verification Output</text>
    <text x="62.5" y="63" fill="#b3c0d6" font-family="'Space Grotesk', sans-serif" font-size="8" text-anchor="middle">Audit state logged</text>
  </g>
</svg>
"""
        st.markdown(
            f"""
            <div class="sp-home-signal sp-home-reveal" style="padding: 1.5rem 1rem; text-align: center; margin-bottom: 1.5rem;">
                {svg_verif_diagram}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="sp-card">
                <h3>Detailed Verification Records</h3>
                <p>Syntax validity and before/after scanner comparison for generated patches.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        filtered_verif = filter_dataframe(verification_df, ["decision", "status", "patched_parse_valid", "severity", "test_id"])
        st.dataframe(filtered_verif, use_container_width=True, hide_index=True)

with tab2:
    render_section_title("Patch Candidates")
    if candidates_df is None:
        render_missing_file_warning("full_patch_candidates.csv")
    else:
        st.markdown(
            """
            <div class="sp-card">
                <h3>Selected Findings</h3>
                <p>Findings selected for LLM patch generation.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        filtered_cand = filter_dataframe(candidates_df, ["severity", "test_id", "selected_for_patching", "llm_priority"])
        st.dataframe(filtered_cand, use_container_width=True, hide_index=True)

render_section_title("Decision Meanings", "Verified means scanner-verified under the configured verification logic, not fully proven secure.")
col1, col2 = st.columns(2)
with col1:
    st.markdown(
        f"""
        <div class="sp-kpi-card success" style="min-height: 120px;">
            <div>
                <div class="sp-kpi-label">{render_status_badge("Verified")}</div>
                <div class="sp-kpi-value" style="font-size: 1.15rem; margin-top: 0.4rem; font-weight: 700;">Compiles &amp; Resolved</div>
            </div>
            <div class="sp-kpi-subtext" style="margin-top: 0.4rem;">The patch compiles and the specific SAST warning was removed.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="sp-kpi-card warn" style="min-height: 120px; margin-top: 1rem;">
            <div>
                <div class="sp-kpi-label">{render_status_badge("Target remains")}</div>
                <div class="sp-kpi-value" style="font-size: 1.15rem; margin-top: 0.4rem; font-weight: 700;">Warning Persists</div>
            </div>
            <div class="sp-kpi-subtext" style="margin-top: 0.4rem;">The patch compiles, but the scanner still flags the original vulnerability.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f"""
        <div class="sp-kpi-card danger" style="min-height: 120px;">
            <div>
                <div class="sp-kpi-label">{render_status_badge("Regression")}</div>
                <div class="sp-kpi-value" style="font-size: 1.15rem; margin-top: 0.4rem; font-weight: 700;">New Threat Detected</div>
            </div>
            <div class="sp-kpi-subtext" style="margin-top: 0.4rem;">The patch compiles and fixes the original issue, but introduces a new equal or higher severity vulnerability.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="sp-kpi-card" style="min-height: 120px; margin-top: 1rem;">
            <div>
                <div class="sp-kpi-label">{render_status_badge("Invalid patch")}</div>
                <div class="sp-kpi-value" style="font-size: 1.15rem; margin-top: 0.4rem; font-weight: 700;">Syntax Errors</div>
            </div>
            <div class="sp-kpi-subtext" style="margin-top: 0.4rem;">The LLM output contains Python syntax errors and cannot be scanned.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
