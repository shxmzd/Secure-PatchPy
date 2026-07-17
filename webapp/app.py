import streamlit as st

from webapp.ui import (
    inject_global_styles,
    inject_motion,
    render_sidebar_brand,
    render_sidebar_workspace,
    render_sidebar_footer,
)
from webapp.utils import get_results_dir


st.set_page_config(
    page_title="SecurePatch-Py Dashboard",
    page_icon=":material/shield:",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_styles()

with st.sidebar:
    render_sidebar_brand()

pages = {
    "Overview": [
        st.Page("pages/1_Home.py", title="Home", icon=":material/home:"),
        st.Page("pages/2_How_It_Works.py", title="How It Works", icon=":material/account_tree:"),
        st.Page("pages/3_How_To_Use.py", title="How To Use", icon=":material/terminal:"),
    ],
    "Analysis": [
        st.Page("pages/4_Results_Overview.py", title="Results Overview", icon=":material/analytics:"),
        st.Page("pages/5_Scanner_Findings.py", title="Scanner Findings", icon=":material/bug_report:"),
        st.Page("pages/6_Triage_Results.py", title="Triage Results", icon=":material/rule:"),
        st.Page("pages/7_Patch_Verification.py", title="Patch Verification", icon=":material/verified:"),
    ],
    "Outputs": [
        st.Page("pages/8_Downloads.py", title="Downloads", icon=":material/download:"),
        st.Page("pages/9_Limitations.py", title="Limitations", icon=":material/report:"),
    ],
}

pg = st.navigation(pages)

with st.sidebar:
    render_sidebar_workspace(get_results_dir())
    render_sidebar_footer()

pg.run()

# Progressive-enhancement motion (KPI count-up, card spotlight). Runs after
# page content so the elements it animates already exist in the DOM.
inject_motion()

