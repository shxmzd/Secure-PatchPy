from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any

import streamlit as st
import streamlit.components.v1 as components


ARTIFACTS = [
    ("full_metrics_summary.json", "Metrics"),
    ("full_normalized_findings.csv", "Findings"),
    ("full_patch_candidates.csv", "Patches"),
    ("full_verification_results.csv", "Verification"),
]


def inject_global_styles() -> None:
    """Inject the shared SecurePatch-Py high-end glass dashboard styles."""
    st.markdown(
        """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

    :root {
        /* ---- Mid-tone "Twilight Slate" surface system ---- */
        --sp-bg: #2a3550;
        --sp-bg-2: #33445f;
        --sp-bg-3: #3a4c6e;
        --sp-surface: #3c4c70;
        --sp-surface-2: #46587c;
        --sp-glass: rgba(60, 76, 112, 0.46);
        --sp-glass-strong: rgba(72, 90, 128, 0.58);
        --sp-glass-soft: rgba(60, 76, 112, 0.32);
        --sp-sidebar-1: #364564;
        --sp-sidebar-2: #2a3853;

        /* ---- Borders & dividers ---- */
        --sp-border: rgba(160, 180, 220, 0.16);
        --sp-border-strong: rgba(160, 180, 220, 0.30);
        --sp-border-accent: rgba(76, 197, 245, 0.40);
        --sp-hairline: rgba(150, 210, 255, 0.55);

        /* ---- Text ---- */
        --sp-text: #f3f6fb;
        --sp-muted: #b3c0d6;
        --sp-faint: #8c9ab6;

        /* ---- Accents ---- */
        --sp-primary: #4d8dff;
        --sp-primary-dark: #2563eb;
        --sp-accent: #4cc5f5;
        --sp-primary-soft: rgba(77, 141, 255, 0.16);
        --sp-success: #34d399;
        --sp-warning: #fbbf24;
        --sp-danger: #fb7185;
        --sp-purple: #a78bfa;
        --sp-accent-grad: linear-gradient(115deg, #4d8dff, #a78bfa 45%, #4cc5f5);

        /* ---- Type & elevation ---- */
        --sp-disp: 'Space Grotesk', sans-serif;
        --sp-sans: 'Inter', system-ui, sans-serif;
        --sp-mono: 'JetBrains Mono', monospace;
        --sp-shadow: 0 30px 70px rgba(10, 16, 30, 0.46);
        --sp-shadow-soft: 0 16px 38px rgba(10, 16, 30, 0.30);
        --sp-radius: 18px;
        --sp-ease: cubic-bezier(0.16, 1, 0.3, 1);
    }

    html, body, [class*="css"], .stApp, p, span, div, label, input, button {
        font-family: var(--sp-sans);
    }

    /* ============================================================
       ANIMATED AURORA BACKDROP
       ============================================================ */
    .stApp {
        color: var(--sp-text);
        background-color: var(--sp-bg);
        background-image:
            radial-gradient(1200px 700px at 10% -6%, rgba(77, 141, 255, 0.22), transparent 60%),
            radial-gradient(1100px 800px at 100% 0%, rgba(167, 139, 250, 0.18), transparent 55%),
            linear-gradient(180deg, #2f3b59 0%, #2a3550 55%, #222c43 100%);
        background-attachment: fixed;
    }
    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;
        background:
            linear-gradient(rgba(150, 180, 230, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(150, 180, 230, 0.05) 1px, transparent 1px);
        background-size: 38px 38px;
        -webkit-mask: radial-gradient(1100px 640px at 50% 6%, #000, transparent 82%);
        mask: radial-gradient(1100px 640px at 50% 6%, #000, transparent 82%);
        opacity: 0.6;
    }
    .stApp::after {
        content: "";
        position: fixed;
        width: 46vw; height: 46vw;
        left: -8vw; top: -10vw;
        border-radius: 50%;
        pointer-events: none;
        z-index: 0;
        background: radial-gradient(circle, rgba(76, 197, 245, 0.32), transparent 65%);
        filter: blur(70px);
        opacity: 0.6;
        animation: spDrift 20s ease-in-out infinite;
    }

    /* Streamlit top toolbar: make it float (transparent) so it never covers content */
    header[data-testid="stHeader"] {
        background: transparent !important;
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);
    }

    .block-container {
        position: relative;
        z-index: 1;
        max-width: min(1560px, calc(100vw - 3rem));
        width: 100%;
        margin-left: auto;
        margin-right: auto;
        padding-top: 4.75rem;
        padding-left: clamp(1.25rem, 2.2vw, 2.4rem);
        padding-right: clamp(1.25rem, 2.2vw, 2.4rem);
        padding-bottom: 2.6rem;
        animation: spPageIn 560ms var(--sp-ease) both;
    }

    h1, h2, h3, h4, h5 { font-family: var(--sp-disp); letter-spacing: -0.01em; }

    /* ============================================================
       SIDEBAR
       ============================================================ */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(54, 69, 100, 0.62), rgba(34, 44, 67, 0.62)) !important;
        border-right: 1px solid var(--sp-border) !important;
        box-shadow: 14px 0 50px rgba(10, 16, 30, 0.42) !important;
        backdrop-filter: blur(20px) !important;
        -webkit-backdrop-filter: blur(20px) !important;
    }
    section[data-testid="stSidebar"]::before {
        content: "";
        position: absolute;
        inset: 0;
        pointer-events: none;
        background: linear-gradient(180deg, rgba(76, 197, 245, 0.05), transparent 38%);
        opacity: 0.9;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding: 1.15rem 0.9rem 1.5rem;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] {
        display: flex;
        flex-direction: column;
        gap: 0.2rem;
        padding-top: 0.15rem;
    }

    /* Group / section headers */
    section[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"],
    section[data-testid="stSidebar"] [data-testid="stNavSectionHeader"],
    section[data-testid="stSidebar"] [data-testid="stSidebarNavigation"] span:not(a span),
    section[data-testid="stSidebar"] [data-testid="stHeading"] h2,
    section[data-testid="stSidebar"] [data-testid="stHeading"] h3 {
        color: #94a6c6 !important;
        font-family: var(--sp-mono) !important;
        font-size: 0.66rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.22em !important;
        text-transform: uppercase !important;
        opacity: 1;
        margin: 1.05rem 0 0.35rem 0.7rem !important;
        padding-top: 0 !important;
    }

    /* Nav links — aligned rows with a sliding active pill feel */
    section[data-testid="stSidebar"] a {
        display: flex !important;
        align-items: center !important;
        min-height: 44px !important;
        gap: 0.75rem !important;
        padding: 0.55rem 0.85rem !important;
        border-radius: 13px !important;
        margin: 0 !important;
        border: 1px solid transparent !important;
        transition: background 220ms var(--sp-ease), border-color 220ms var(--sp-ease),
                    transform 220ms var(--sp-ease), box-shadow 220ms var(--sp-ease) !important;
    }
    section[data-testid="stSidebar"] a span {
        color: #cdd8ec !important;
        font-weight: 500 !important;
        font-size: 0.92rem !important;
    }
    section[data-testid="stSidebar"] a [data-testid="stIconMaterial"] {
        color: #8ea3c4 !important;
        font-size: 1.2rem !important;
        flex-shrink: 0;
        transition: color 220ms var(--sp-ease), transform 220ms var(--sp-ease);
    }
    section[data-testid="stSidebar"] a:hover {
        background: rgba(76, 197, 245, 0.10) !important;
        border-color: rgba(76, 197, 245, 0.22) !important;
        box-shadow: 0 8px 22px rgba(10, 16, 30, 0.30) !important;
        transform: translateX(3px);
    }
    section[data-testid="stSidebar"] a:hover [data-testid="stIconMaterial"] {
        color: var(--sp-accent) !important;
        transform: scale(1.08);
    }
    section[data-testid="stSidebar"] [aria-current="page"] {
        background: linear-gradient(135deg, rgba(77, 141, 255, 0.28), rgba(167, 139, 250, 0.20)) !important;
        border: 1px solid rgba(76, 197, 245, 0.34) !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.07), 0 8px 24px rgba(36, 99, 235, 0.25) !important;
        position: relative;
    }
    section[data-testid="stSidebar"] [aria-current="page"] span { color: #ffffff !important; font-weight: 600 !important; }
    section[data-testid="stSidebar"] [aria-current="page"] [data-testid="stIconMaterial"] { color: var(--sp-accent) !important; }
    section[data-testid="stSidebar"] [aria-current="page"]::before {
        content: "";
        position: absolute;
        left: 0.3rem; top: 22%; bottom: 22%;
        width: 3px;
        border-radius: 9px;
        background: linear-gradient(180deg, var(--sp-accent), var(--sp-purple));
        box-shadow: 0 0 12px var(--sp-accent);
    }
    section[data-testid="stSidebar"] [data-testid="stTextInput"] input {
        font-family: var(--sp-mono);
        font-size: 0.78rem;
        background-color: rgba(60, 76, 112, 0.42) !important;
        border-color: var(--sp-border) !important;
        color: var(--sp-text) !important;
    }

    /* ============================================================
       GLASS PANELS  (gradient-border + glass)
       ============================================================ */
    .sp-sidebar-brand,
    .sp-hero,
    .sp-page-hero,
    .sp-card,
    .sp-kpi-card,
    .sp-workflow-card,
    .sp-action-card,
    .sp-download-card,
    .sp-callout,
    .sp-code-card {
        position: relative;
        overflow: hidden;
        border: 1px solid var(--sp-border) !important;
        background: linear-gradient(150deg, var(--sp-glass), var(--sp-glass-soft)) !important;
        box-shadow: var(--sp-shadow-soft) !important;
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
    }
    /* gradient hairline border via mask */
    .sp-card::after,
    .sp-kpi-card::after,
    .sp-workflow-card::after,
    .sp-action-card::after,
    .sp-download-card::after,
    .sp-code-card::after,
    .sp-callout::after {
        content: "";
        position: absolute;
        inset: 0;
        border-radius: inherit;
        padding: 1px;
        pointer-events: none;
        background: linear-gradient(140deg, var(--sp-hairline), transparent 42%);
        -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        opacity: 0.6;
    }
    .sp-sidebar-brand::after,
    .sp-hero::after,
    .sp-page-hero::after {
        content: "";
        position: absolute;
        top: 0; left: 16px; right: 16px;
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--sp-hairline), transparent);
        pointer-events: none;
    }

    .sp-sidebar-brand {
        margin: 0 0 1.1rem;
        padding: 1.05rem 1.1rem;
        border-radius: 16px;
        background:
            radial-gradient(circle at 85% 12%, rgba(76, 197, 245, 0.16), transparent 7rem),
            linear-gradient(150deg, var(--sp-glass-strong), var(--sp-glass)) !important;
        border: 1px solid var(--sp-border-strong) !important;
    }
    .sp-sidebar-scanline {
        position: relative; height: 2px; margin-top: 0.85rem;
        border-radius: 999px; overflow: hidden; background: rgba(76, 197, 245, 0.10);
    }
    .sp-sidebar-scanline::before {
        content: ""; display: block; width: 36%; height: 100%; border-radius: inherit;
        background: linear-gradient(90deg, transparent, var(--sp-primary), var(--sp-accent), transparent);
        animation: spSidebarScan 2.8s ease-in-out infinite;
    }
    .sp-sidebar-brand-title {
        display: flex; align-items: center; gap: 0.7rem;
        color: var(--sp-text); font-family: var(--sp-disp);
        font-size: 1.04rem; font-weight: 600; letter-spacing: -0.01em;
    }
    .sp-sidebar-subtitle { margin: 0.45rem 0 0.8rem; color: var(--sp-faint); font-size: 0.78rem; font-family: var(--sp-mono); }
    .sp-sidebar-status-grid { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.25rem; }

    .sp-logo-mark {
        position: relative;
        display: inline-flex; width: 2.25rem; height: 2.25rem;
        align-items: center; justify-content: center;
        border-radius: 13px; color: #ffffff;
        background: var(--sp-accent-grad);
        font-weight: 700; font-family: var(--sp-mono);
        box-shadow: 0 8px 22px rgba(77, 141, 255, 0.5);
    }
    .sp-logo-mark::after {
        content: ""; position: absolute; inset: -3px; border-radius: 16px; padding: 2px;
        background: conic-gradient(from 0deg, #4cc5f5, #a78bfa, #4d8dff, #4cc5f5);
        -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
        -webkit-mask-composite: xor; mask-composite: exclude;
        animation: spSpin 6s linear infinite; opacity: 0.9;
    }

    .sp-status-pill, .sp-badge, .sp-file-badge {
        display: inline-flex; align-items: center; width: fit-content;
        border-radius: 8px; padding: 0.35rem 0.7rem;
        font-size: 0.72rem; font-weight: 500; line-height: 1; letter-spacing: 0.02em;
        white-space: nowrap; font-family: var(--sp-mono); transition: all 180ms var(--sp-ease);
    }
    .sp-status-pill { color: var(--sp-accent); background: rgba(76, 197, 245, 0.12); border: 1px solid rgba(76, 197, 245, 0.26); }
    .sp-status-pill.success { color: var(--sp-success); background: rgba(52, 211, 153, 0.13); border-color: rgba(52, 211, 153, 0.28); }
    .sp-status-pill.warn { color: var(--sp-warning); background: rgba(251, 191, 36, 0.13); border-color: rgba(251, 191, 36, 0.28); }
    .sp-status-pill.danger { color: var(--sp-danger); background: rgba(251, 113, 133, 0.13); border-color: rgba(251, 113, 133, 0.28); }
    .sp-status-pill.pulse { animation: spBadgePulse 2.2s ease-in-out infinite; }
    .sp-badge {
        color: #dfe9fb; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14);
        backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    }
    .sp-badge:hover, .sp-status-pill:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(76, 197, 245, 0.16); }

    /* ============================================================
       HERO  (editorial + animated wordmark)
       ============================================================ */
    .sp-hero, .sp-page-hero {
        color: #ffffff;
        border-radius: 26px;
        background:
            radial-gradient(420px circle at 92% 6%, rgba(76, 197, 245, 0.18), transparent 60%),
            radial-gradient(360px circle at 6% 0%, rgba(167, 139, 250, 0.16), transparent 60%),
            linear-gradient(140deg, rgba(64, 82, 124, 0.55), rgba(40, 52, 80, 0.46)) !important;
        border: 1px solid var(--sp-border-strong) !important;
        box-shadow: var(--sp-shadow) !important;
    }
    .sp-hero { padding: clamp(1.8rem, 4vw, 2.9rem); margin-bottom: 1.5rem; }
    .sp-page-hero { padding: 1.6rem 1.8rem; margin-bottom: 1.4rem; }

    .sp-hero-kicker, .sp-page-kicker {
        display: inline-flex; align-items: center; gap: 0.6rem;
        margin-bottom: 0.9rem; color: var(--sp-accent);
        font-family: var(--sp-mono); font-size: 0.74rem; font-weight: 500;
        text-transform: uppercase; letter-spacing: 0.16em;
        padding: 0.4rem 0.8rem; border: 1px solid rgba(76, 197, 245, 0.3);
        border-radius: 999px; background: rgba(76, 197, 245, 0.08);
    }
    .sp-hero-kicker::before, .sp-page-kicker::before {
        content: ""; width: 7px; height: 7px; border-radius: 999px;
        background: var(--sp-accent); box-shadow: 0 0 10px var(--sp-accent);
        animation: spBadgePulse 2.4s ease-in-out infinite;
    }
    .sp-hero h1, .sp-page-hero h1 {
        margin: 0.4rem 0 0;
        font-family: var(--sp-disp); font-weight: 700; letter-spacing: -0.03em; line-height: 1.02;
        background: linear-gradient(115deg, #ffffff 20%, #bcd6ff 50%, #cbb8ff 80%);
        background-size: 200% auto;
        -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
        animation: spSheen 6s linear infinite;
    }
    .sp-hero h1 { font-size: clamp(2.4rem, 5.5vw, 4.2rem); }
    .sp-page-hero h1 { font-size: clamp(1.9rem, 4vw, 2.6rem); }
    .sp-hero h2 { margin: 0.6rem 0 0; color: #d6e0f2; font-family: var(--sp-disp); font-size: clamp(1.05rem, 2vw, 1.4rem); font-weight: 500; }
    .sp-hero p, .sp-page-hero p { max-width: 820px; margin: 0.9rem 0 0; color: var(--sp-muted); font-size: 0.96rem; line-height: 1.65; }
    .sp-badge-row { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 1.3rem; }

    .sp-section-title {
        margin: 2rem 0 0.6rem; color: var(--sp-text); font-family: var(--sp-disp);
        font-size: 1.45rem; font-weight: 600; letter-spacing: -0.02em;
        display: flex; align-items: center; gap: 0.7rem;
    }
    .sp-section-title::before { content: ""; width: 26px; height: 2px; border-radius: 2px; background: var(--sp-accent-grad); }
    .sp-section-copy { color: var(--sp-muted); font-size: 0.92rem; line-height: 1.6; margin: -0.1rem 0 1rem; max-width: 760px; }

    /* ============================================================
       CARDS
       ============================================================ */
    .sp-card, .sp-kpi-card, .sp-workflow-card, .sp-action-card, .sp-download-card, .sp-code-card {
        border-radius: var(--sp-radius);
        animation: spCardIn 600ms var(--sp-ease) both;
        transition: transform 320ms var(--sp-ease), box-shadow 320ms var(--sp-ease), border-color 320ms var(--sp-ease);
    }
    .sp-card:hover, .sp-kpi-card:hover, .sp-workflow-card:hover, .sp-action-card:hover, .sp-download-card:hover {
        transform: translateY(-6px);
        border-color: var(--sp-border-strong) !important;
        box-shadow: 0 26px 52px rgba(10, 16, 30, 0.5), 0 0 0 1px rgba(76, 197, 245, 0.12) !important;
    }
    .sp-card { height: 100%; padding: 1.3rem; }
    .sp-card h3, .sp-workflow-card h3, .sp-action-card h3, .sp-download-card h3, .sp-code-card h3 {
        margin: 0 0 0.5rem; color: var(--sp-text); font-family: var(--sp-disp); font-size: 1.1rem; font-weight: 600;
    }
    .sp-card p, .sp-workflow-card p, .sp-action-card p, .sp-download-card p, .sp-code-card p, .sp-callout p {
        margin: 0; color: var(--sp-muted); line-height: 1.6; font-size: 0.9rem;
    }

    .sp-kpi-card { min-height: 132px; padding: 1.25rem; display: flex; flex-direction: column; justify-content: space-between; border-radius: var(--sp-radius); }
    .sp-kpi-card::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: var(--sp-accent-grad); border-radius: inherit; pointer-events: none; z-index: 2; }
    .sp-kpi-card.success::before { background: linear-gradient(90deg, var(--sp-success), #6ee7b7); }
    .sp-kpi-card.warn::before { background: linear-gradient(90deg, var(--sp-warning), #fcd34d); }
    .sp-kpi-card.danger::before { background: linear-gradient(90deg, var(--sp-danger), #fda4af); }
    .sp-kpi-card.purple::before { background: linear-gradient(90deg, var(--sp-purple), #c4b5fd); }
    .sp-kpi-label { color: var(--sp-muted); font-family: var(--sp-mono); font-size: 0.7rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; }
    .sp-kpi-value { margin-top: 0.45rem; color: var(--sp-text); font-family: var(--sp-disp); font-size: clamp(2rem, 4vw, 2.6rem); font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; }
    .sp-kpi-subtext { margin-top: 0.55rem; color: var(--sp-faint); font-size: 0.8rem; line-height: 1.4; }

    .sp-workflow-card, .sp-action-card { min-height: 180px; padding: 1.25rem; }
    .sp-workflow-card { display: flex; flex-direction: column; gap: 0.65rem; }
    .sp-workflow-top { display: flex; align-items: center; justify-content: space-between; }
    .sp-workflow-number { display: inline-flex; width: 2.3rem; height: 2.3rem; align-items: center; justify-content: center; border-radius: 12px; color: var(--sp-accent); background: rgba(76, 197, 245, 0.12); border: 1px solid rgba(76, 197, 245, 0.26); font-weight: 700; font-family: var(--sp-mono); font-size: 0.82rem; }
    .sp-workflow-icon { color: var(--sp-accent); font-family: var(--sp-mono); font-size: 0.72rem; font-weight: 500; letter-spacing: 0.12em; }
    .sp-action-card { min-height: 128px; }

    .sp-callout { padding: 1.05rem 1.2rem; margin-top: 1.3rem; border-radius: var(--sp-radius); border-left: 3px solid var(--sp-accent) !important; }
    .sp-callout b { color: var(--sp-text); font-weight: 600; }
    .sp-code-card { padding: 1.2rem; margin-bottom: 1rem; }
    .sp-download-card { padding: 1.2rem; margin-bottom: 0.9rem; }
    .sp-timeline-step { color: var(--sp-purple); font-family: var(--sp-mono); font-size: 0.72rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; }

    .sp-advanced-row { display: flex; justify-content: space-between; gap: 0.75rem; padding: 0.45rem 0; border-bottom: 1px solid rgba(160, 180, 220, 0.1); font-family: var(--sp-sans); font-size: 0.84rem; }
    .sp-advanced-row span { color: var(--sp-text) !important; }
    .sp-file-badge { padding: 0.25rem 0.55rem; color: var(--sp-accent); background: rgba(76, 197, 245, 0.12); border: 1px solid rgba(76, 197, 245, 0.26); font-size: 0.68rem; border-radius: 6px; }

    section[data-testid="stSidebar"] details {
        border-radius: 14px;
        border: 1px solid var(--sp-border) !important;
        background: rgba(60, 76, 112, 0.32) !important;
        box-shadow: 0 8px 18px rgba(10, 16, 30, 0.26) !important;
        padding: 0.2rem 0.35rem;
    }
    section[data-testid="stSidebar"] details summary { color: var(--sp-text) !important; font-weight: 500 !important; font-size: 0.82rem; }

    /* ============================================================
       STREAMLIT NATIVE COMPONENTS
       ============================================================ */
    div[data-testid="stMetric"], div[data-testid="metric-container"] {
        border-radius: var(--sp-radius) !important; overflow: hidden;
        border: 1px solid var(--sp-border) !important; box-shadow: var(--sp-shadow-soft) !important;
        background: linear-gradient(150deg, var(--sp-glass), var(--sp-glass-soft)) !important;
        padding: 0.95rem 1.1rem !important;
        transition: transform 220ms var(--sp-ease), border-color 220ms var(--sp-ease);
    }
    div[data-testid="stMetric"]:hover { transform: translateY(-3px); border-color: var(--sp-border-accent) !important; }
    div[data-testid="stMetric"] label, div[data-testid="metric-container"] label {
        color: var(--sp-muted) !important; font-family: var(--sp-mono) !important; font-size: 0.72rem !important; text-transform: uppercase !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"], div[data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: var(--sp-text) !important; font-family: var(--sp-disp) !important; font-weight: 700 !important; font-variant-numeric: tabular-nums;
    }

    div[data-testid="stTabs"] [role="tablist"] {
        gap: 0.4rem; border-radius: 14px !important; padding: 0.3rem !important;
        background: var(--sp-glass-soft) !important; border: 1px solid var(--sp-border) !important;
        backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
    }
    div[data-testid="stTabs"] button {
        border-radius: 10px !important; color: var(--sp-muted) !important; font-weight: 500 !important;
        border: none !important; padding: 0.4rem 0.85rem !important; transition: all 180ms var(--sp-ease) !important;
    }
    div[data-testid="stTabs"] button:hover { color: var(--sp-text) !important; background: rgba(76, 197, 245, 0.08) !important; }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #ffffff !important;
        background: linear-gradient(135deg, rgba(77, 141, 255, 0.32), rgba(76, 197, 245, 0.2)) !important;
        box-shadow: 0 6px 16px rgba(36, 99, 235, 0.24) !important;
    }

    .stAlert { border-radius: 14px !important; border: 1px solid var(--sp-border) !important; background: linear-gradient(150deg, var(--sp-glass), var(--sp-glass-soft)) !important; color: var(--sp-text) !important; }

    .stButton button, .stDownloadButton button, [data-testid="stPageLink"] a {
        border-radius: 12px !important; border: 1px solid rgba(76, 197, 245, 0.3) !important;
        background: linear-gradient(135deg, rgba(77, 141, 255, 0.2), rgba(167, 139, 250, 0.14)) !important;
        color: #e7f1ff !important; font-weight: 600 !important; font-family: var(--sp-sans) !important;
        transition: all 200ms var(--sp-ease) !important;
    }
    .stButton button *, .stDownloadButton button *, [data-testid="stPageLink"] a *, [data-testid="stPageLink"] a span, [data-testid="stPageLink"] a p { color: #e7f1ff !important; }
    .stButton button:hover, .stDownloadButton button:hover, [data-testid="stPageLink"] a:hover {
        transform: translateY(-2px) !important; border-color: rgba(76, 197, 245, 0.55) !important;
        background: linear-gradient(135deg, rgba(77, 141, 255, 0.3), rgba(167, 139, 250, 0.2)) !important;
        box-shadow: 0 12px 26px rgba(36, 99, 235, 0.3) !important;
    }
    .stButton button:active, .stDownloadButton button:active, [data-testid="stPageLink"] a:active { transform: translateY(0) scale(0.99) !important; }

    div[data-testid="stDataFrame"], div[data-testid="stTable"] {
        border-radius: 14px !important; overflow: hidden;
        border: 1px solid var(--sp-border) !important; box-shadow: var(--sp-shadow-soft) !important;
    }
    div[data-testid="stTextInput"] input, div[data-testid="stNumberInput"] input, div[data-baseweb="select"] > div {
        background-color: var(--sp-glass-soft) !important; border-color: var(--sp-border) !important; color: var(--sp-text) !important; border-radius: 10px !important;
    }
    div[data-baseweb="tag"] { background: linear-gradient(135deg, rgba(77, 141, 255, 0.32), rgba(76, 197, 245, 0.22)) !important; border-radius: 7px !important; }

    a:focus-visible, button:focus-visible, input:focus-visible, [tabindex]:focus-visible {
        outline: 2px solid var(--sp-accent) !important; outline-offset: 2px !important; border-radius: 8px;
    }

    code, pre { font-family: var(--sp-mono) !important; border-radius: 12px !important; }

    ::-webkit-scrollbar { width: 11px; height: 11px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: linear-gradient(180deg, rgba(160, 180, 220, 0.3), rgba(160, 180, 220, 0.18)); border-radius: 999px; border: 2px solid transparent; background-clip: padding-box; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(76, 197, 245, 0.45); background-clip: padding-box; }

    /* Scanner sweep panels */
    .sp-scanner-panel { position: relative; overflow: hidden; }
    .sp-scanner-panel::before {
        content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
        background: linear-gradient(90deg, transparent, var(--sp-accent), transparent);
        box-shadow: 0 0 10px var(--sp-accent); opacity: 0.4; animation: spScanBeam 4s linear infinite; pointer-events: none; z-index: 10;
    }
    @keyframes spScanBeam { 0% { top: 0%; } 50% { top: 100%; } 100% { top: 0%; } }

    /* Sidebar footer */
    .sp-sidebar-footer-wrap { margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid var(--sp-border); }
    .sp-sidebar-footer {
        background: linear-gradient(150deg, var(--sp-glass-strong), var(--sp-glass));
        border: 1px solid var(--sp-border-strong); border-radius: 14px; padding: 0.85rem; position: relative; overflow: hidden;
    }
    .sp-sidebar-footer-grid { position: absolute; inset: 0; opacity: 0.07; background-image: linear-gradient(0deg, var(--sp-accent) 1px, transparent 1px), linear-gradient(90deg, var(--sp-accent) 1px, transparent 1px); background-size: 9px 9px; pointer-events: none; }
    .sp-sidebar-footer-status { display: flex; align-items: center; gap: 0.5rem; line-height: 1; }
    .sp-sidebar-footer-dot { width: 8px; height: 8px; border-radius: 999px; background-color: var(--sp-success); box-shadow: 0 0 10px var(--sp-success); flex-shrink: 0; animation: spBadgePulse 2.4s ease-in-out infinite; }
    .sp-sidebar-footer-label { font-family: var(--sp-mono); font-size: 0.66rem; color: var(--sp-muted); text-transform: uppercase; letter-spacing: 0.06em; }
    .sp-sidebar-footer-title { margin-top: 0.45rem; font-family: var(--sp-disp); font-size: 0.82rem; font-weight: 500; color: var(--sp-text); }
    .sp-sidebar-footer-tags { display: flex; gap: 0.35rem; margin-top: 0.5rem; flex-wrap: wrap; }
    .sp-sidebar-footer-tag { border-radius: 6px; padding: 3px 7px; font-family: var(--sp-mono); font-size: 0.6rem; line-height: 1; }
    .sp-sidebar-footer-tag.version { background: rgba(76, 197, 245, 0.13); border: 1px solid rgba(76, 197, 245, 0.28); color: var(--sp-accent); }
    .sp-sidebar-footer-tag.mode { background: rgba(167, 139, 250, 0.13); border: 1px solid rgba(167, 139, 250, 0.28); color: var(--sp-purple); }

    /* ============================================================
       KEYFRAMES
       ============================================================ */
    @keyframes spPageIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes spCardIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes spBadgePulse { 0%,100% { box-shadow: 0 0 0 0 rgba(76, 197, 245, 0); } 50% { box-shadow: 0 0 0 5px rgba(76, 197, 245, 0.18); } }
    @keyframes spSidebarScan { from { transform: translateX(-120%); } to { transform: translateX(310%); } }
    @keyframes spSheen { to { background-position: 200% center; } }
    @keyframes spSpin { to { transform: rotate(360deg); } }
    @keyframes spDrift { 50% { transform: translate(14vw, 8vh) scale(1.15); } }
    @keyframes spShimmer { from { transform: translateX(-100%); } to { transform: translateX(250%); } }

    @media (max-width: 760px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .sp-hero, .sp-page-hero { border-radius: 18px; padding: 1.3rem; }
        .sp-kpi-card, .sp-workflow-card, .sp-action-card { min-height: auto; }
    }

    /* ============================================================
       ROBOT ASSISTANT
       ============================================================ */
    /* Vertically center the hero text column against the taller robot column */
    [data-testid="stHorizontalBlock"]:has(iframe) { align-items: center; }

    .sp-robot-container { position: relative; display: flex; align-items: center; justify-content: center; min-height: 240px; perspective: 1200px; }
    .sp-robot-panel {
        position: relative; width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
        border-radius: 18px; border: 1px solid rgba(76, 197, 245, 0.28);
        background: linear-gradient(140deg, rgba(54, 69, 102, 0.6), rgba(44, 58, 86, 0.5)) !important;
        box-shadow: 0 0 50px rgba(76, 197, 245, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.06), var(--sp-shadow-soft) !important;
        backdrop-filter: blur(30px); -webkit-backdrop-filter: blur(30px); overflow: hidden;
        animation: spRobotPanelIn 700ms var(--sp-ease) both;
    }
    .sp-robot-panel::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 1px; background: linear-gradient(90deg, transparent, var(--sp-hairline), transparent); pointer-events: none; }
    .sp-robot-grid { position: absolute; inset: 0; opacity: 0.05; background-image: linear-gradient(0deg, var(--sp-accent) 1px, transparent 1px), linear-gradient(90deg, var(--sp-accent) 1px, transparent 1px); background-size: 18px 18px; pointer-events: none; }
    .sp-robot-content { position: relative; display: flex; flex-direction: column; align-items: center; gap: 0.7rem; z-index: 2; padding: 1.3rem 1.5rem; }
    .sp-robot-visual { position: relative; width: 180px; height: 180px; display: flex; align-items: flex-start; justify-content: center; animation: spRobotFloat 5s ease-in-out infinite; perspective: 1000px; background: radial-gradient(ellipse 170px 170px at center, transparent 0%, rgba(44, 58, 86, 0.45) 70%, rgba(44, 58, 86, 0.85) 100%); }
    .sp-robot-image { width: 100%; height: auto; max-height: 160px; object-fit: contain; filter: brightness(0.95) contrast(1.12) saturate(1.1) drop-shadow(0 0 5px rgba(0, 0, 0, 0.45)) drop-shadow(0 0 40px rgba(76, 197, 245, 0.45)); animation: spRobotTilt 6s ease-in-out infinite; position: relative; z-index: 2; }
    .sp-robot-halo { position: absolute; width: 240px; height: 240px; top: 50%; left: 50%; transform: translate(-50%, -50%); border-radius: 50%; background: radial-gradient(circle at 35% 35%, rgba(76, 197, 245, 0.45), rgba(167, 139, 250, 0.18), transparent 70%), radial-gradient(circle at 65% 65%, rgba(77, 141, 255, 0.22), transparent 60%); animation: spRobotGlow 3.2s ease-in-out infinite; pointer-events: none; z-index: 0; box-shadow: 0 0 80px rgba(76, 197, 245, 0.32), 0 0 120px rgba(167, 139, 250, 0.18), inset 0 0 80px rgba(76, 197, 245, 0.22); }
    .sp-robot-platform { position: absolute; bottom: -25px; left: 50%; transform: translateX(-50%); width: 150px; height: 12px; border-radius: 50%; background: radial-gradient(ellipse at center, rgba(76, 197, 245, 0.38), rgba(167, 139, 250, 0.12), transparent 80%); box-shadow: 0 0 50px rgba(76, 197, 245, 0.42), 0 0 90px rgba(167, 139, 250, 0.22), inset 0 -4px 15px rgba(76, 197, 245, 0.3); filter: blur(0.5px); pointer-events: none; z-index: 1; }
    .sp-robot-platform::before { content: ""; position: absolute; inset: -14px; border: 1.5px solid rgba(76, 197, 245, 0.28); border-radius: 50%; background: conic-gradient(from 0deg, rgba(76, 197, 245, 0.32), rgba(167, 139, 250, 0.22), rgba(76, 197, 245, 0.32)); opacity: 0.7; animation: spRobotPlatformSpin 7s linear infinite; }
    .sp-robot-overlay { position: absolute; inset: -20px; border-radius: 50%; background: conic-gradient(from 0deg at 50% 50%, rgba(76, 197, 245, 0.4) 0deg, rgba(167, 139, 250, 0.28) 80deg, rgba(77, 141, 255, 0.32) 160deg, rgba(167, 139, 250, 0.22) 240deg, rgba(76, 197, 245, 0.4) 360deg); animation: spRobotGlow 4.5s ease-in-out infinite; pointer-events: none; z-index: 0; opacity: 0.5; }
    .sp-robot-scanner { position: absolute; top: 20%; left: 50%; transform: translateX(-50%); width: 95%; height: 2.5px; background: linear-gradient(90deg, transparent, var(--sp-accent) 20%, var(--sp-primary) 50%, var(--sp-accent) 80%, transparent); border-radius: 999px; box-shadow: 0 0 16px rgba(76, 197, 245, 0.7), 0 0 32px rgba(76, 197, 245, 0.3); animation: spRobotScanner 4.5s ease-in-out infinite; pointer-events: none; z-index: 3; }
    .sp-robot-particles { position: absolute; inset: -40px; pointer-events: none; z-index: 1; }
    .sp-robot-particle { position: absolute; width: 2.5px; height: 2.5px; border-radius: 50%; background: radial-gradient(circle, var(--sp-accent), var(--sp-primary)); box-shadow: 0 0 8px rgba(76, 197, 245, 0.8); animation: spRobotParticleFloat 7s ease-in-out infinite; }
    .sp-robot-tag { font-family: var(--sp-mono); font-size: 0.68rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em; color: var(--sp-accent); padding: 0.4rem 0.85rem; border: 1px solid rgba(76, 197, 245, 0.28); border-radius: 8px; background: rgba(76, 197, 245, 0.1); display: inline-block; }
    .sp-robot-message { font-family: var(--sp-mono); font-size: 0.8rem; color: var(--sp-muted); text-align: center; max-width: 200px; line-height: 1.4; animation: spRobotMessageFade 1s ease-out both; }
    .sp-page-hero-with-robot { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; align-items: center; }
    .sp-page-hero-content { display: flex; flex-direction: column; }
    .sp-page-hero-robot { display: flex; align-items: center; justify-content: center; }

    @keyframes spRobotFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-15px); } }
    @keyframes spRobotTilt { 0%, 100% { transform: rotateY(0deg) rotateZ(0deg); } 25% { transform: rotateY(-3deg) rotateZ(-0.5deg); } 50% { transform: rotateY(0deg) rotateZ(0deg); } 75% { transform: rotateY(3deg) rotateZ(0.5deg); } }
    @keyframes spRobotGlow { 0%, 100% { opacity: 0.4; transform: scale(1); } 50% { opacity: 0.7; transform: scale(1.12); } }
    @keyframes spRobotScanner { 0% { top: 10%; opacity: 0; } 10% { opacity: 1; } 50% { top: 90%; opacity: 1; } 100% { top: 110%; opacity: 0; } }
    @keyframes spRobotPlatformSpin { from { transform: translateX(-50%) rotate(0deg); } to { transform: translateX(-50%) rotate(360deg); } }
    @keyframes spRobotParticleFloat { 0%, 100% { opacity: 0.3; transform: translate(0, 0) scale(1); } 50% { opacity: 0.8; transform: translate(var(--tx), var(--ty)) scale(1.1); } }
    @keyframes spRobotMessageFade { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes spRobotPanelIn { from { opacity: 0; transform: scale(0.96) translateY(12px); } to { opacity: 1; transform: scale(1) translateY(0); } }

    @media (max-width: 1024px) {
        .sp-page-hero-with-robot { grid-template-columns: 1fr; gap: 1.5rem; }
        .sp-robot-visual { width: 160px; height: 160px; }
        .sp-robot-image { max-height: 145px; }
        .sp-robot-platform { width: 120px; }
    }
    @media (max-width: 760px) {
        .sp-robot-visual { width: 140px; height: 140px; }
        .sp-robot-image { max-height: 130px; }
        .sp-robot-platform { width: 100px; }
        .sp-robot-content { padding: 1.5rem 1rem; gap: 0.6rem; }
        .sp-robot-panel { min-height: 240px; }
        .sp-robot-message { font-size: 0.75rem; max-width: 160px; }
    }

    @media (prefers-reduced-motion: reduce) {
        .stApp::after, .sp-hero h1, .sp-logo-mark::after, .sp-sidebar-scanline::before,
        .sp-robot-visual, .sp-robot-image, .sp-robot-halo, .sp-robot-overlay,
        .sp-robot-platform, .sp-robot-scanner, .sp-robot-particle, .sp-robot-panel, .sp-robot-message {
            animation: none !important;
        }
        *, *::before, *::after {
            animation-duration: 0.001ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.001ms !important;
            scroll-behavior: auto !important;
        }
    }
</style>
""",
        unsafe_allow_html=True,
    )


def inject_motion() -> None:
    """Progressive-enhancement JS (runs in a 0-height component iframe).

    Streamlit strips <script> from st.markdown, so motion that needs JS is
    injected via components.html, which reaches into the parent document.
    Animates KPI numbers counting up and adds a cursor-follow spotlight to
    cards. Fails silently and never affects layout if anything is unavailable.
    """
    components.html(
        """
<script>
(function () {
  try {
    var d = window.parent.document;
    if (window.parent.matchMedia && window.parent.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    /* ---- count-up on KPI values ---- */
    var fmt = new Intl.NumberFormat();
    function countUp(el) {
      var raw = (el.textContent || '').trim().replace(/,/g, '');
      var target = parseFloat(raw);
      if (isNaN(target) || !isFinite(target)) { el.setAttribute('data-counted', '1'); return; }
      el.setAttribute('data-counted', '1');
      var start = null, dur = 1100;
      function step(t) {
        start = start || t;
        var p = Math.min((t - start) / dur, 1);
        var e = 1 - Math.pow(1 - p, 3);
        el.textContent = fmt.format(Math.round(target * e));
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = fmt.format(target);
      }
      requestAnimationFrame(step);
    }
    function scan() {
      d.querySelectorAll('.sp-kpi-value:not([data-counted])').forEach(countUp);
    }
    scan();
    setTimeout(scan, 350);
    setTimeout(scan, 900);

    /* ---- cursor-follow spotlight on cards ---- */
    if (!d.body.hasAttribute('data-sp-spotlight')) {
      d.body.setAttribute('data-sp-spotlight', '1');
      var sel = '.sp-card,.sp-kpi-card,.sp-workflow-card,.sp-action-card,.sp-download-card';
      d.addEventListener('mousemove', function (ev) {
        var card = ev.target.closest ? ev.target.closest(sel) : null;
        if (!card) return;
        var r = card.getBoundingClientRect();
        card.style.setProperty('--sp-mx', (ev.clientX - r.left) + 'px');
        card.style.setProperty('--sp-my', (ev.clientY - r.top) + 'px');
      }, { passive: true });
      var st = d.createElement('style');
      st.textContent = '.sp-card,.sp-kpi-card,.sp-workflow-card,.sp-action-card,.sp-download-card{}' +
        '.sp-card::before,.sp-workflow-card::before,.sp-action-card::before,.sp-download-card::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;transition:opacity .3s;background:radial-gradient(260px circle at var(--sp-mx,50%) var(--sp-my,50%),rgba(76,197,245,.14),transparent 60%);z-index:1}' +
        '.sp-card:hover::before,.sp-workflow-card:hover::before,.sp-action-card:hover::before,.sp-download-card:hover::before{opacity:1}' +
        '.sp-kpi-card{}';
      d.head.appendChild(st);
    }
  } catch (e) { /* no-op */ }
})();
</script>
""",
        height=0,
    )


def render_loading_splash() -> None:
    """Render a short first-session splash screen."""
    if st.session_state.get("sp_splash_seen"):
        return
    st.session_state["sp_splash_seen"] = True
    st.markdown(
        """
        <div class="sp-splash" aria-hidden="true">
            <div class="sp-splash-card">
                <div class="sp-splash-orbit"></div>
                <div class="sp-splash-shield">SP</div>
                <h1 class="sp-splash-title" data-text="SecurePatch-Py">SecurePatch-Py</h1>
                <p><strong>Scanner-Verified LLM-Assisted Python Patching</strong></p>
                <div class="sp-splash-status">
                    <span>Initializing secure interface...</span>
                    <span>Checking report workspace...</span>
                    <span>Loading audit dashboard...</span>
                </div>
                <div class="sp-scan-line"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand() -> None:
    st.markdown(
        """
        <div class="sp-sidebar-brand">
            <div class="sp-sidebar-brand-title">
                <span class="sp-logo-mark">SP</span>
                <span>SecurePatch-Py</span>
            </div>
            <div class="sp-sidebar-subtitle">Read-only audit dashboard</div>
            <div class="sp-sidebar-status-grid">
                <span class="sp-status-pill pulse">Read-only</span>
                <span class="sp-status-pill">Audit mode</span>
            </div>
            <div class="sp-sidebar-scanline"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_workspace(results_dir: Path) -> None:
    connected = results_dir.is_dir()
    status_class = "success" if connected else "warn"
    status_label = "Results connected" if connected else "Results missing"

    with st.expander("Advanced workspace", expanded=False):
        st.text_input(
            "Results directory",
            value=str(results_dir),
            disabled=True,
            help="Dashboard is read-only",
        )
        st.markdown(
            f'<span class="sp-status-pill {status_class}">{status_label}</span>',
            unsafe_allow_html=True,
        )
        st.markdown("##### Artefact checks")
        for file_name, label in ARTIFACTS:
            exists = (results_dir / file_name).is_file()
            tone = "success" if exists else "warn"
            state = "Available" if exists else "Missing"
            st.markdown(
                f"""
                <div class="sp-advanced-row">
                    <span>{escape(label)}</span>
                    <span class="sp-status-pill {tone}">{state}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_page_header(title: str, subtitle: str, badges: list[str] | None = None) -> None:
    badge_html = ""
    if badges:
        badge_html = '<div class="sp-badge-row">' + "".join(
            f'<span class="sp-badge">{escape(badge)}</span>' for badge in badges
        ) + "</div>"
    st.markdown(
        f"""
        <section class="sp-page-hero">
            <div class="sp-page-kicker">SecurePatch-Py</div>
            <h1>{escape(title)}</h1>
            <p>{escape(subtitle)}</p>
            {badge_html}
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_section_title(title: str, subtitle: str | None = None) -> None:
    st.markdown(f'<div class="sp-section-title">{escape(title)}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="sp-section-copy">{escape(subtitle)}</p>', unsafe_allow_html=True)


def format_value(value: Any) -> str:
    if value in (None, ""):
        return "N/A"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.2f}".rstrip("0").rstrip(".")
    return str(value)


def render_kpi_card(label: str, value: Any, caption: str | None = None, tone: str = "default") -> None:
    tone_class = "" if tone == "default" else tone
    st.markdown(
        f"""
        <div class="sp-kpi-card {escape(tone_class)}">
            <div>
                <div class="sp-kpi-label">{escape(label)}</div>
                <div class="sp-kpi-value">{escape(format_value(value))}</div>
            </div>
            <div class="sp-kpi-subtext">{escape(caption or "Pipeline metric")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(label: str, tone: str = "default") -> str:
    cls = "" if tone == "default" else tone
    return f'<span class="sp-status-pill {escape(cls)}">{escape(label)}</span>'


def render_empty_state(message: str) -> None:
    st.markdown(
        f"""
        <div class="sp-card">
            <h3>No data available</h3>
            <p>{escape(message)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_readonly_callout() -> None:
    st.markdown(
        """
        <div class="sp-callout">
            <p>This dashboard is read-only. It displays existing CLI artefacts and does not run scans, call LLMs, generate patches, or modify files.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_footer() -> None:
    """Render a compact technical profile card at the bottom of the sidebar."""
    st.markdown(
        '<div class="sp-sidebar-footer-wrap">'
        '<div class="sp-sidebar-footer">'
        '<div class="sp-sidebar-footer-grid"></div>'
        '<div class="sp-sidebar-footer-status">'
        '<div class="sp-sidebar-footer-dot"></div>'
        '<span class="sp-sidebar-footer-label">System Secure</span>'
        '</div>'
        '<div class="sp-sidebar-footer-title">SecurePatch-Py Dashboard</div>'
        '<div class="sp-sidebar-footer-tags">'
        '<span class="sp-sidebar-footer-tag version">v1.0.0</span>'
        '<span class="sp-sidebar-footer-tag mode">Audit Mode</span>'
        '</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )


_ROBOT_DEFAULT_MESSAGES = {
    "home": "SecurePatch-Py dashboard online.",
    "how_it_works": "Pipeline sequence ready.",
    "how_to_use": "CLI workflow guidance loaded.",
    "results_overview": "Execution metrics loaded.",
    "scanner_findings": "Finding explorer active.",
    "triage_results": "Triage analysis ready.",
    "patch_verification": "Verification engine active.",
    "downloads": "Artefacts ready for export.",
    "limitations": "Review boundaries loaded.",
}

# Fully coded, mouse-interactive SVG robot (no image asset). Rendered inside a
# components.html iframe so its JS can run: eyes + head track the cursor, it
# waves on hover/idle, blinks, and floats. __MSG__ is the only injected value.
_ROBOT_HTML = """
<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
html,body{height:100%}
body{font-family:'JetBrains Mono',ui-monospace,monospace;overflow:hidden;background:transparent}
.panel{position:relative;height:100%;min-height:336px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.6rem;
  border-radius:20px;border:1px solid rgba(76,197,245,.28);overflow:hidden;
  background:radial-gradient(130% 90% at 88% 6%,rgba(76,197,245,.16),transparent 60%),linear-gradient(140deg,rgba(54,69,102,.92),rgba(40,52,80,.9));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.07)}
.panel::before{content:"";position:absolute;inset:0;opacity:.06;pointer-events:none;
  background-image:linear-gradient(0deg,#4cc5f5 1px,transparent 1px),linear-gradient(90deg,#4cc5f5 1px,transparent 1px);background-size:20px 20px}
.panel::after{content:"";position:absolute;top:0;left:16px;right:16px;height:1px;pointer-events:none;background:linear-gradient(90deg,transparent,rgba(150,210,255,.6),transparent)}
.stage{position:relative;width:210px;height:206px;display:flex;align-items:center;justify-content:center}
.halo{position:absolute;width:200px;height:200px;border-radius:50%;pointer-events:none;
  background:radial-gradient(circle at 40% 35%,rgba(76,197,245,.3),rgba(167,139,250,.12),transparent 70%);filter:blur(4px);animation:halo 3.4s ease-in-out infinite}
svg{position:relative;width:208px;height:228px;overflow:visible}
#botFloat{animation:bob 5s ease-in-out infinite}
#bot{transition:transform .25s ease-out}
#head{transform-box:view-box;transform-origin:130px 150px;transition:transform .14s ease-out}
#eyes{transform-box:view-box;transition:transform .1s ease-out}
.eye{transform-box:fill-box;transform-origin:center;animation:blink 4.8s infinite}
#armR{transform-box:view-box;transform-origin:184px 184px}
#armR.wave{animation:wave 1.4s ease-in-out}
#ant{animation:pulse 2s ease-in-out infinite}
#chest{animation:pulse 2.6s ease-in-out infinite}
.shadow{animation:shadow 5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
#scan{animation:scan 3.8s ease-in-out infinite}
.tag{font-size:.66rem;font-weight:700;letter-spacing:.14em;color:#4cc5f5;padding:.36rem .82rem;border:1px solid rgba(76,197,245,.3);border-radius:8px;background:rgba(76,197,245,.1)}
.msg{font-size:.78rem;color:#b3c0d6;text-align:center;max-width:212px;line-height:1.4}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-11px)}}
@keyframes halo{0%,100%{opacity:.5;transform:scale(1)}50%{opacity:.8;transform:scale(1.07)}}
@keyframes blink{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}
@keyframes wave{0%,100%{transform:rotate(0)}25%{transform:rotate(-17deg)}50%{transform:rotate(6deg)}75%{transform:rotate(-17deg)}}
@keyframes pulse{0%,100%{opacity:.75;filter:drop-shadow(0 0 3px #4cc5f5)}50%{opacity:1;filter:drop-shadow(0 0 8px #4cc5f5)}}
@keyframes shadow{0%,100%{opacity:.5;transform:scaleX(1)}50%{opacity:.34;transform:scaleX(.85)}}
@keyframes scan{0%{transform:translateY(-42px);opacity:0}12%{opacity:.85}50%{opacity:.85}88%{opacity:0}100%{transform:translateY(42px);opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head>
<body>
<div class="panel" id="panel">
  <div class="stage"><div class="halo"></div>
  <svg viewBox="0 0 260 296" role="img" aria-label="SecurePatch AI assistant robot">
    <defs>
      <linearGradient id="shell" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#c5d0e0"/></linearGradient>
      <radialGradient id="eyeg" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#d4f4ff"/><stop offset="1" stop-color="#27b3e6"/></radialGradient>
    </defs>
    <ellipse class="shadow" cx="130" cy="286" rx="62" ry="8" fill="rgba(76,197,245,.30)"/>
    <g id="botFloat"><g id="bot">
      <g id="armL"><rect x="62" y="178" width="15" height="46" rx="7.5" fill="url(#shell)" stroke="#9fb0cc" stroke-width="2"/><circle cx="69" cy="228" r="9" fill="#22303f"/></g>
      <g id="armR"><rect x="185" y="150" width="15" height="44" rx="7.5" fill="url(#shell)" stroke="#9fb0cc" stroke-width="2"/><circle cx="192" cy="146" r="9" fill="#22303f"/></g>
      <rect x="84" y="170" width="92" height="86" rx="26" fill="url(#shell)" stroke="#9fb0cc" stroke-width="2"/>
      <rect x="120" y="156" width="20" height="18" fill="#aeb9cc"/>
      <circle id="chest" cx="130" cy="206" r="16" fill="#0f2433" stroke="#4cc5f5" stroke-width="2"/>
      <path d="M130 198 l7 2.6 v5.4 c0 4.4 -3.4 7 -7 7.8 -3.6 -0.8 -7 -3.4 -7 -7.8 v-5.4 z" fill="#4cc5f5"/>
      <rect x="100" y="250" width="24" height="14" rx="7" fill="url(#shell)" stroke="#9fb0cc" stroke-width="2"/>
      <rect x="136" y="250" width="24" height="14" rx="7" fill="url(#shell)" stroke="#9fb0cc" stroke-width="2"/>
      <g id="head">
        <line x1="130" y1="60" x2="130" y2="44" stroke="#aeb9cc" stroke-width="3" stroke-linecap="round"/>
        <circle id="ant" cx="130" cy="40" r="6" fill="#4cc5f5"/>
        <rect x="60" y="96" width="9" height="26" rx="4.5" fill="#4cc5f5"/>
        <rect x="191" y="96" width="9" height="26" rx="4.5" fill="#4cc5f5"/>
        <rect x="66" y="64" width="128" height="94" rx="30" fill="url(#shell)" stroke="#9fb0cc" stroke-width="2"/>
        <rect x="80" y="78" width="100" height="64" rx="22" fill="#0f2030"/>
        <g id="eyes">
          <circle class="eye" cx="110" cy="110" r="9.5" fill="url(#eyeg)"/>
          <circle class="eye" cx="150" cy="110" r="9.5" fill="url(#eyeg)"/>
        </g>
        <path d="M117 127 q13 9 26 0" stroke="#4cc5f5" stroke-width="3" fill="none" stroke-linecap="round"/>
      </g>
      <line id="scan" x1="80" y1="150" x2="180" y2="150" stroke="#4cc5f5" stroke-width="2" opacity="0"/>
    </g></g>
  </svg></div>
  <span class="tag">AI ASSISTANT</span>
  <div class="msg">__MSG__</div>
</div>
<script>
(function(){
  var p=document.getElementById('panel'),bot=document.getElementById('bot'),head=document.getElementById('head'),eyes=document.getElementById('eyes'),armR=document.getElementById('armR');
  var rm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function wave(){armR.classList.remove('wave');requestAnimationFrame(function(){requestAnimationFrame(function(){armR.classList.add('wave');});});}
  if(!rm){
    p.addEventListener('mousemove',function(e){
      var r=p.getBoundingClientRect();
      var dx=(e.clientX-r.left)/r.width-0.5, dy=(e.clientY-r.top)/r.height-0.5;
      eyes.style.transform='translate('+(dx*16)+'px,'+(dy*11)+'px)';
      head.style.transform='translate('+(dx*7)+'px,'+(dy*5)+'px) rotate('+(dx*9)+'deg)';
      bot.style.transform='translate('+(dx*9)+'px,'+(dy*6)+'px)';
    });
    p.addEventListener('mouseleave',function(){eyes.style.transform='';head.style.transform='';bot.style.transform='';});
    p.addEventListener('mouseenter',wave);
    setTimeout(wave,600); setInterval(wave,7000);
  }
})();
</script>
</body></html>
"""


def render_robot_assistant(page_context: str, message: str | None = None) -> None:
    """Render a coded, mouse-interactive SVG robot assistant (no image asset).

    Eyes and head follow the cursor, the robot waves on hover and on an idle
    timer, blinks, and floats. Runs in a components.html iframe so its JS works.
    """
    display_message = message or _ROBOT_DEFAULT_MESSAGES.get(
        page_context.lower(), "SecurePatch-Py ready."
    )
    components.html(_ROBOT_HTML.replace("__MSG__", escape(display_message)), height=360, scrolling=False)


def render_hero_with_robot(
    title: str,
    subtitle: str,
    description: str | None = None,
    badges: list[str] | None = None,
    robot_message: str | None = None,
    page_context: str = "default",
) -> None:
    """
    Render a full hero section with robot assistant on the right.
    Uses Streamlit columns for responsive layout.

    Args:
        title: Page title
        subtitle: Page subtitle
        description: Optional longer description text
        badges: Optional list of badge labels
        robot_message: Optional custom robot message
        page_context: Page identifier for robot defaults
    """
    badge_html = ""
    if badges:
        badge_html = '<div class="sp-badge-row">' + "".join(
            f'<span class="sp-badge">{escape(badge)}</span>' for badge in badges
        ) + "</div>"

    description_html = ""
    if description:
        description_html = f'<p style="margin:0.7rem 0 0; color:#b3c0d6; font-size:0.95rem; line-height:1.65; max-width:820px;">{escape(description)}</p>'

    # Use columns for side-by-side desktop layout, stacked mobile
    col_text, col_robot = st.columns([1.2, 1], gap="medium")

    with col_text:
        st.markdown(
            f"""
            <div class="sp-page-kicker">SecurePatch-Py</div>
            <h1 style="margin:0.4rem 0 0.4rem; font-family:'Space Grotesk',sans-serif; font-weight:700; letter-spacing:-0.03em; line-height:1.02; font-size:clamp(2.2rem,5vw,3.4rem); background:linear-gradient(115deg,#ffffff 20%,#bcd6ff 50%,#cbb8ff 80%); background-size:200% auto; -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; animation:spSheen 6s linear infinite;">{escape(title)}</h1>
            <div style="font-family:'Space Grotesk',sans-serif; font-weight:500; color:#d6e0f2; font-size:clamp(1.05rem,2vw,1.35rem); letter-spacing:-0.01em;">{escape(subtitle)}</div>
            {description_html}
            {badge_html}
            """,
            unsafe_allow_html=True,
        )

    with col_robot:
        # The interactive robot component is itself the glass panel (its own
        # styling lives inside the iframe), so no outer wrapper is needed.
        render_robot_assistant(page_context, robot_message)
