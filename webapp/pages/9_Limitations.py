from html import escape

import streamlit as st

from webapp.ui import render_hero_with_robot
from webapp.utils import render_sidebar


def limitation_card(number: int, title: str, text: str) -> None:
    st.markdown(
        f"""
        <div class="sp-kpi-card warn" style="min-height: 120px; margin-bottom: 0.9rem;">
            <div>
                <div class="sp-kpi-label">Risk {number:02d}</div>
                <div class="sp-kpi-value" style="font-size: 1.05rem; margin-top: 0.4rem; font-weight: 700;">{escape(title)}</div>
            </div>
            <div class="sp-kpi-subtext" style="margin-top: 0.4rem;">{escape(text)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


render_sidebar()

render_hero_with_robot(
    title="Limitations",
    subtitle="System boundaries and caveats",
    robot_message="Review boundaries and system caveats loaded.",
    page_context="limitations",
)

st.markdown(
    """
    <div class="sp-callout">
        <p>
            Security tooling should make its limits explicit. SecurePatch-Py is an audit and
            decision-support workflow, not a proof of complete software safety.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns(2)

with left:
    limitation_card(
        1,
        "Bandit scanner baseline",
        "Bandit is the implemented SAST baseline for this dashboard's artefacts. Its rule set can produce false positives and can miss issues outside its analysis model.",
    )
    limitation_card(
        2,
        "Semgrep is optional or future work",
        "Semgrep should be treated as optional or future work unless it is explicitly implemented and represented in the generated artefacts.",
    )
    limitation_card(
        3,
        "Scanner verification is not proof",
        "A verified patch means the configured scanner target no longer triggers under current verification logic. It is not a full proof of security.",
    )
    limitation_card(
        4,
        "Functional correctness",
        "The pipeline checks parse validity, but it does not fully guarantee application behavior. A security patch may still require functional tests.",
    )

with right:
    limitation_card(
        5,
        "LLM variability",
        "Large language model outputs can vary across model versions, providers, and quantized setups. Outputs should be reviewed as probabilistic suggestions.",
    )
    limitation_card(
        6,
        "Manual review remains necessary",
        "SecurePatch-Py assists reviewers by filtering noise and drafting scanner-verified patch candidates. It is not designed to replace human review.",
    )
    limitation_card(
        7,
        "Dataset representativeness",
        "Benchmark prompts and generated samples may not represent all production Python systems, frameworks, or organization-specific security policies.",
    )
    limitation_card(
        8,
        "Read-only dashboard",
        "The dashboard displays existing artefacts only. It does not perform repair, trigger LLM generation, run scanners, or modify files.",
    )
