import base64

import streamlit as st

from webapp.utils import render_sidebar
from webapp.ui import render_hero_with_robot


PIPELINE_HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

    :root {
        --bg: #2a3550;
        --text: #f3f6fb;
        --muted: #b3c0d6;
        --glass: rgba(60, 76, 112, 0.74);
        --glass-strong: rgba(72, 90, 128, 0.86);
        --border: rgba(76, 197, 245, 0.20);
        --shadow: 0 22px 55px rgba(8, 13, 26, 0.48);
        --blue: #4d8dff;
        --teal: #14b8a6;
        --amber: #f59e0b;
        --purple: #a78bfa;
    }

    * {
        box-sizing: border-box;
    }

    body {
        margin: 0;
        color: var(--text);
        font-family: 'Inter', sans-serif;
        background-color: var(--bg);
        background-image: 
            radial-gradient(circle at 10% 20%, rgba(59, 130, 246, 0.1), transparent 35rem),
            radial-gradient(circle at 90% 80%, rgba(139, 92, 246, 0.06), transparent 35rem),
            linear-gradient(rgba(76, 197, 245, 0.02) 1px, transparent 1px),
            linear-gradient(90deg, rgba(76, 197, 245, 0.02) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 28px 28px, 28px 28px;
        overflow-x: hidden;
    }

    .page {
        min-height: 100vh;
        padding: 6px 2px 26px;
    }

    .hero,
    .pipeline-shell,
    .explain-card,
    .note-card {
        position: relative;
        overflow: hidden;
        border: 1px solid var(--border);
        border-radius: 20px;
        background: linear-gradient(140deg, var(--glass), rgba(60, 76, 112, 0.54));
        box-shadow: var(--shadow);
        backdrop-filter: blur(25px);
        -webkit-backdrop-filter: blur(25px);
    }

    .hero {
        padding: clamp(24px, 4vw, 42px);
        color: white;
        background:
            radial-gradient(circle at 90% 10%, rgba(76, 197, 245, 0.15), transparent 22rem),
            radial-gradient(circle at 10% 0%, rgba(139, 92, 246, 0.1), transparent 18rem),
            linear-gradient(140deg, #3a4c6e 0%, #33445f 60%, #2c3a55 100%);
        border: 1px solid rgba(76, 197, 245, 0.22);
    }

    .hero::after,
    .pipeline-shell::after,
    .phase::after,
    .step-card::after,
    .explain-card::after,
    .note-card::after {
        content: "";
        position: absolute;
        top: 0;
        left: 18px;
        right: 18px;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(76, 197, 245, 0.2), transparent);
        pointer-events: none;
    }

    .kicker {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        color: #4cc5f5;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        font-weight: 700;
        margin-bottom: 14px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .mark {
        display: inline-flex;
        width: 32px;
        height: 32px;
        align-items: center;
        justify-content: center;
        border-radius: 8px;
        color: #fff;
        background: linear-gradient(135deg, #1d4ed8, #4d8dff);
        border: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 4px 10px rgba(59, 130, 246, 0.3);
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
    }

    h1 {
        margin: 0;
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(32px, 5vw, 54px);
        line-height: 1.05;
        letter-spacing: -0.02em;
        font-weight: 800;
    }

    .subtitle {
        margin: 12px 0 0;
        color: var(--muted);
        font-size: clamp(16px, 2.2vw, 22px);
        font-weight: 600;
    }

    .description {
        max-width: 850px;
        margin: 16px 0 0;
        color: var(--muted);
        font-size: 15px;
        line-height: 1.6;
    }

    .badges {
        display: flex;
        flex-wrap: wrap;
        gap: 9px;
        margin-top: 22px;
    }

    .badge {
        border-radius: 6px;
        padding: 6px 12px;
        color: #4cc5f5;
        background: rgba(76, 197, 245, 0.08);
        border: 1px solid rgba(76, 197, 245, 0.18);
        font-size: 11px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: 0.02em;
    }

    .toolbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        margin: 22px 0 12px;
    }

    .toolbar-title {
        margin: 0;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.25rem;
        font-weight: 800;
        letter-spacing: -0.01em;
    }

    .toolbar-copy {
        margin: 4px 0 0;
        color: var(--muted);
        font-size: 0.88rem;
        line-height: 1.45;
    }

    .replay {
        appearance: none;
        border: 1px solid rgba(76, 197, 245, 0.22);
        border-radius: 10px;
        padding: 11px 18px;
        color: #4cc5f5;
        background: linear-gradient(135deg, rgba(76, 197, 245, 0.08), rgba(139, 92, 246, 0.05));
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        cursor: pointer;
        transition: all 180ms ease;
    }

    .replay:hover {
        border-color: rgba(76, 197, 245, 0.45);
        background: linear-gradient(135deg, rgba(76, 197, 245, 0.14), rgba(139, 92, 246, 0.10));
        transform: translateY(-1px);
    }

    .pipeline-shell {
        padding: clamp(16px, 2.8vw, 28px);
    }

    .phase-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 16px;
        align-items: stretch;
    }

    .phase {
        position: relative;
        min-width: 0;
        border-radius: 18px;
        border: 1px solid rgba(76, 197, 245, 0.1);
        background: linear-gradient(140deg, rgba(66, 84, 122, 0.64), rgba(60, 76, 112, 0.50));
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
        padding: 14px;
        opacity: 0;
        transform: translateY(16px);
        transition: opacity 360ms cubic-bezier(0.16, 1, 0.3, 1), transform 360ms cubic-bezier(0.16, 1, 0.3, 1);
    }

    .phase.visible {
        opacity: 1;
        transform: translateY(0);
    }

    .phase-head {
        min-height: 88px;
        padding: 4px 2px 12px;
    }

    .phase-label {
        display: inline-flex;
        border-radius: 4px;
        padding: 4px 8px;
        color: white;
        font-family: 'JetBrains Mono', monospace;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    .phase h2 {
        margin: 10px 0 4px;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 15px;
        font-weight: 700;
        line-height: 1.2;
    }

    .phase p {
        margin: 0;
        color: var(--muted);
        font-size: 12px;
        line-height: 1.45;
    }

    .steps {
        display: grid;
        gap: 12px;
    }

    .step-card {
        position: relative;
        min-height: 132px;
        padding: 14px;
        border-radius: 14px;
        border: 1px solid rgba(76, 197, 245, 0.12);
        background: linear-gradient(140deg, rgba(64, 82, 120, 0.72), rgba(54, 70, 104, 0.58));
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
        opacity: 0;
        transform: translateY(12px) scale(0.985);
        transition: opacity 320ms ease, transform 320ms ease, border-color 320ms ease, box-shadow 320ms ease;
    }

    .step-card.visible {
        opacity: 1;
        transform: translateY(0) scale(1);
    }

    .step-card.active {
        transform: translateY(-3px) scale(1.01);
        border-color: var(--accent) !important;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35), 0 0 10px var(--glow) !important;
    }

    .step-card.done {
        border-color: rgba(16, 185, 129, 0.25);
    }

    .step-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin-bottom: 10px;
    }

    .step-no {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 32px;
        height: 26px;
        border-radius: 6px;
        color: var(--accent);
        background: var(--soft);
        border: 1px solid var(--line);
        font-size: 11px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }

    .status {
        border-radius: 4px;
        padding: 3px 6px;
        color: var(--muted);
        background: rgba(148, 163, 184, 0.08);
        font-size: 9px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .step-card.active .status {
        color: var(--accent);
        background: var(--soft);
        border: 1px solid var(--line);
    }

    .step-card.done .status {
        color: #10b981;
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.18);
    }

    .step-card h3 {
        margin: 0;
        color: var(--text);
        font-family: 'Space Grotesk', sans-serif;
        font-size: 14px;
        font-weight: 700;
        line-height: 1.3;
    }

    .step-card p {
        margin: 8px 0 0;
        color: var(--muted);
        font-size: 10px;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .connector {
        position: relative;
        height: 22px;
        margin: -2px 0;
        opacity: 0;
    }

    .connector::before {
        content: "";
        position: absolute;
        left: 19px;
        top: 0;
        bottom: 0;
        width: 2px;
        border-radius: 999px;
        background: rgba(76, 197, 245, 0.08);
    }

    .connector::after {
        content: "";
        position: absolute;
        left: 19px;
        top: 0;
        width: 2px;
        height: 0;
        border-radius: 999px;
        background: linear-gradient(180deg, var(--accent), rgba(255,255,255,0.05));
        box-shadow: 0 0 10px var(--accent);
    }

    .connector.flowing {
        opacity: 1;
    }

    .connector.flowing::after {
        animation: drawLine 520ms ease forwards;
    }

    .pulse {
        position: absolute;
        left: 14px;
        top: -2px;
        width: 12px;
        height: 12px;
        border-radius: 999px;
        background: var(--accent);
        box-shadow: 0 0 8px var(--accent);
        opacity: 0;
    }

    .connector.flowing .pulse {
        animation: pulseTravel 520ms ease forwards;
    }

    .completion {
        display: grid;
        grid-template-columns: auto 1fr;
        gap: 14px;
        align-items: center;
        margin-top: 16px;
        padding: 16px;
        border-radius: 16px;
        border: 1px solid rgba(76, 197, 245, 0.15);
        background: linear-gradient(140deg, rgba(72, 90, 128, 0.82), rgba(60, 76, 112, 0.66));
        opacity: 0;
        transform: translateY(12px);
        transition: opacity 420ms cubic-bezier(0.16, 1, 0.3, 1), transform 420ms cubic-bezier(0.16, 1, 0.3, 1);
    }

    .completion.visible {
        opacity: 1;
        transform: translateY(0);
    }

    .completion-mark {
        display: inline-flex;
        width: 42px;
        height: 42px;
        align-items: center;
        justify-content: center;
        border-radius: 10px;
        color: white;
        background: linear-gradient(135deg, #4d8dff, #a78bfa);
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3);
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
    }

    .completion h3 {
        margin: 0;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 15px;
        font-weight: 700;
    }

    .completion p {
        margin: 4px 0 0;
        color: var(--muted);
        font-size: 12px;
        line-height: 1.45;
    }

    .explain-card,
    .note-card {
        margin-top: 16px;
        padding: 18px;
    }

    .explain-card h2,
    .note-card h2 {
        margin: 0 0 8px;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 18px;
        font-weight: 700;
        letter-spacing: -0.01em;
    }

    .explain-card p,
    .note-card p {
        margin: 0;
        color: var(--muted);
        font-size: 14px;
        line-height: 1.6;
    }

    .phase.input {
        --accent: var(--blue);
        --soft: rgba(59, 130, 246, 0.08);
        --line: rgba(59, 130, 246, 0.18);
        --glow: rgba(59, 130, 246, 0.2);
    }

    .phase.scan {
        --accent: var(--teal);
        --soft: rgba(20, 184, 166, 0.08);
        --line: rgba(20, 184, 166, 0.18);
        --glow: rgba(20, 184, 166, 0.2);
    }

    .phase.patch {
        --accent: var(--amber);
        --soft: rgba(245, 158, 11, 0.08);
        --line: rgba(245, 158, 11, 0.18);
        --glow: rgba(245, 158, 11, 0.2);
    }

    .phase.report {
        --accent: var(--purple);
        --soft: rgba(139, 92, 246, 0.08);
        --line: rgba(139, 92, 246, 0.18);
        --glow: rgba(139, 92, 246, 0.2);
    }

    .phase-label {
        background: var(--accent);
    }

    @keyframes drawLine {
        from { height: 0; }
        to { height: 100%; }
    }

    @keyframes pulseTravel {
        0% { opacity: 0; transform: translateY(0) scale(0.8); }
        15% { opacity: 1; }
        100% { opacity: 0; transform: translateY(22px) scale(1.08); }
    }

    @media (max-width: 1120px) {
        .phase-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }

    @media (max-width: 680px) {
        .page {
            padding-bottom: 14px;
        }

        .toolbar {
            align-items: flex-start;
            flex-direction: column;
        }

        .phase-grid {
            grid-template-columns: 1fr;
        }

        .phase-head {
            min-height: auto;
        }

        .hero,
        .pipeline-shell,
        .explain-card,
        .note-card {
            border-radius: 16px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            animation: none !important;
            transition: none !important;
            scroll-behavior: auto !important;
        }

        .phase,
        .step-card,
        .completion {
            opacity: 1 !important;
            transform: none !important;
        }

        .connector {
            opacity: 1 !important;
        }

        .connector::after {
            height: 100% !important;
        }
    }
</style>
</head>
<body>
<main class="page">
    <section class="hero">
        <div class="kicker"><span class="mark">SP</span><span>SecurePatch-Py workflow</span></div>
        <h1>How SecurePatch-Py Works</h1>
        <div class="subtitle">From generated Python code to scanner-verified patch evidence</div>
        <p class="description">
            SecurePatch-Py keeps scanning, triage, patching, verification, and reporting as separate auditable stages.
        </p>
        <div class="badges">
            <span class="badge">CLI-first</span>
            <span class="badge">Read-only dashboard</span>
            <span class="badge">Bandit baseline</span>
            <span class="badge">Local LLM supported</span>
        </div>
    </section>

    <div class="toolbar">
        <div>
            <h2 class="toolbar-title">Animated Pipeline Journey</h2>
            <p class="toolbar-copy">The signal moves from generated code through scanner-verified reporting evidence.</p>
        </div>
        <button class="replay" type="button" id="replay">Replay pipeline animation</button>
    </div>

    <section class="pipeline-shell" aria-label="SecurePatch-Py animated pipeline">
        <div class="phase-grid" id="pipeline">
            <section class="phase input" data-phase>
                <div class="phase-head">
                    <span class="phase-label">Input and Preparation</span>
                    <h2>Input and Preparation</h2>
                    <p>prepares generated Python samples for analysis</p>
                </div>
                <div class="steps">
                    <article class="step-card" data-step="1"><div class="step-top"><span class="step-no">01</span><span class="status">Pending</span></div><h3>Load security prompt generated Python files</h3><p>Dataset prompts</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="2"><div class="step-top"><span class="step-no">02</span><span class="status">Pending</span></div><h3>Parse-check generated files</h3><p>Syntax validation</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="3"><div class="step-top"><span class="step-no">03</span><span class="status">Pending</span></div><h3>Deduplicate generated samples</h3><p>Duplicate reduction</p></article>
                </div>
            </section>

            <section class="phase scan" data-phase>
                <div class="phase-head">
                    <span class="phase-label">Scanning and Triage</span>
                    <h2>Scanning and Triage</h2>
                    <p>detects and prioritises security findings</p>
                </div>
                <div class="steps">
                    <article class="step-card" data-step="4"><div class="step-top"><span class="step-no">04</span><span class="status">Pending</span></div><h3>Run Bandit scan</h3><p>Static security analysis</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="5"><div class="step-top"><span class="step-no">05</span><span class="status">Pending</span></div><h3>Normalize scanner findings</h3><p>Structured schema</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="6"><div class="step-top"><span class="step-no">06</span><span class="status">Pending</span></div><h3>Apply rule-based triage</h3><p>Deterministic filtering</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="7"><div class="step-top"><span class="step-no">07</span><span class="status">Pending</span></div><h3>Apply LLM-assisted triage</h3><p>Contextual prioritisation</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="8"><div class="step-top"><span class="step-no">08</span><span class="status">Pending</span></div><h3>Select patch candidates</h3><p>Candidate selection</p></article>
                </div>
            </section>

            <section class="phase patch" data-phase>
                <div class="phase-head">
                    <span class="phase-label">Patch and Verification</span>
                    <h2>Patch and Verification</h2>
                    <p>produces and validates candidate fixes</p>
                </div>
                <div class="steps">
                    <article class="step-card" data-step="9"><div class="step-top"><span class="step-no">09</span><span class="status">Pending</span></div><h3>Generate candidate patches</h3><p>Local LLM patch generation</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="10"><div class="step-top"><span class="step-no">10</span><span class="status">Pending</span></div><h3>Parse-check patched files</h3><p>Patch syntax validation</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="11"><div class="step-top"><span class="step-no">11</span><span class="status">Pending</span></div><h3>Re-run Bandit on patched files</h3><p>Verification scan</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="12"><div class="step-top"><span class="step-no">12</span><span class="status">Pending</span></div><h3>Compare original and patched findings</h3><p>Delta analysis</p></article>
                    <div class="connector"><span class="pulse"></span></div>
                    <article class="step-card" data-step="13"><div class="step-top"><span class="step-no">13</span><span class="status">Pending</span></div><h3>Assign patch decision state</h3><p>Verified, target remains, regression, invalid, or review</p></article>
                </div>
            </section>

            <section class="phase report" data-phase>
                <div class="phase-head">
                    <span class="phase-label">Reporting</span>
                    <h2>Reporting</h2>
                    <p>stores audit evidence and summary reports</p>
                </div>
                <div class="steps">
                    <article class="step-card" data-step="14"><div class="step-top"><span class="step-no">14</span><span class="status">Pending</span></div><h3>Generate reports</h3><p>JSON, CSV, and HTML artefacts</p></article>
                </div>
            </section>
        </div>

        <div class="completion" id="completion">
            <div class="completion-mark">OK</div>
            <div>
                <h3>Report artefacts ready</h3>
                <p>The workflow ends with structured evidence that the read-only dashboard can present for review.</p>
            </div>
        </div>
    </section>

    <section class="explain-card">
        <h2>Why verification matters</h2>
        <p>
            SecurePatch-Py does not accept an LLM patch purely because it looks correct. The patched file is parse-checked and re-scanned. A patch is only reported as scanner-verified when the configured target finding is removed under the current verification logic and no medium/high regression is detected.
        </p>
    </section>

    <section class="note-card">
        <h2>Read-only dashboard note</h2>
        <p>The dashboard visualises the workflow only. The actual pipeline is executed through the CLI and the dashboard remains read-only.</p>
    </section>
</main>

<script>
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const phases = Array.from(document.querySelectorAll("[data-phase]"));
    const steps = Array.from(document.querySelectorAll("[data-step]"));
    const connectors = Array.from(document.querySelectorAll(".connector"));
    const completion = document.getElementById("completion");
    const replay = document.getElementById("replay");
    let timers = [];

    function clearTimers() {
        timers.forEach((timer) => window.clearTimeout(timer));
        timers = [];
    }

    function setStatus(card, label) {
        const status = card.querySelector(".status");
        if (status) {
            status.textContent = label;
        }
    }

    function reset() {
        clearTimers();
        phases.forEach((phase) => phase.classList.remove("visible"));
        steps.forEach((step) => {
            step.classList.remove("visible", "active", "done");
            setStatus(step, "Pending");
        });
        connectors.forEach((connector) => {
            connector.classList.remove("flowing");
            void connector.offsetWidth;
        });
        completion.classList.remove("visible");
    }

    function showStatic() {
        phases.forEach((phase) => phase.classList.add("visible"));
        steps.forEach((step) => {
            step.classList.add("visible", "done");
            setStatus(step, "Done");
        });
        connectors.forEach((connector) => connector.classList.add("flowing"));
        completion.classList.add("visible");
    }

    function play() {
        reset();
        if (prefersReducedMotion) {
            showStatic();
            return;
        }

        phases.forEach((phase, index) => {
            timers.push(window.setTimeout(() => phase.classList.add("visible"), index * 320));
        });

        const baseDelay = 420;
        const stepDelay = 560;

        steps.forEach((step, index) => {
            const activeAt = baseDelay + index * stepDelay;
            const doneAt = activeAt + 430;
            timers.push(window.setTimeout(() => {
                steps.forEach((item) => item.classList.remove("active"));
                step.classList.add("visible", "active");
                setStatus(step, "Active");
            }, activeAt));

            timers.push(window.setTimeout(() => {
                step.classList.remove("active");
                step.classList.add("done");
                setStatus(step, "Done");
                if (connectors[index]) {
                    connectors[index].classList.add("flowing");
                }
            }, doneAt));
        });

        timers.push(window.setTimeout(() => {
            completion.classList.add("visible");
        }, baseDelay + steps.length * stepDelay + 120));
    }

    replay.addEventListener("click", play);
    play();
</script>
</body>
</html>
"""



def render_static_fallback() -> None:
    phases = [
        (
            "Input and Preparation",
            "prepares generated Python samples for analysis",
            [
                ("01", "Load security prompt generated Python files", "Dataset prompts"),
                ("02", "Parse-check generated files", "Syntax validation"),
                ("03", "Deduplicate generated samples", "Duplicate reduction"),
            ],
        ),
        (
            "Scanning and Triage",
            "detects and prioritises security findings",
            [
                ("04", "Run Bandit scan", "Static security analysis"),
                ("05", "Normalize scanner findings", "Structured schema"),
                ("06", "Apply rule-based triage", "Deterministic filtering"),
                ("07", "Apply LLM-assisted triage", "Contextual prioritisation"),
                ("08", "Select patch candidates", "Candidate selection"),
            ],
        ),
        (
            "Patch and Verification",
            "produces and validates candidate fixes",
            [
                ("09", "Generate candidate patches", "Local LLM patch generation"),
                ("10", "Parse-check patched files", "Patch syntax validation"),
                ("11", "Re-run Bandit on patched files", "Verification scan"),
                ("12", "Compare original and patched findings", "Delta analysis"),
                ("13", "Assign patch decision state", "Verified, target remains, regression, invalid, or review"),
            ],
        ),
        (
            "Reporting",
            "stores audit evidence and summary reports",
            [("14", "Generate reports", "JSON, CSV, and HTML artefacts")],
        ),
    ]

    st.markdown("### How SecurePatch-Py Works")
    st.caption("From generated Python code to scanner-verified patch evidence")
    for phase, caption, items in phases:
        st.markdown(f"#### {phase}")
        st.caption(caption)
        for number, label, subtitle in items:
            st.markdown(f"**Step {number}: {label}**  \n{subtitle}")


render_hero_with_robot(
    title="How SecurePatch-Py Works",
    subtitle="From generated Python code to scanner-verified patch evidence",
    description="SecurePatch-Py keeps scanning, triage, patching, verification, and reporting as separate auditable stages.",
    badges=["CLI-first", "Read-only dashboard", "Bandit baseline", "Local LLM supported"],
    robot_message="Pipeline sequence ready.",
    page_context="how_it_works",
)

render_sidebar()

try:
    import streamlit.components.v1 as components
    components.html(PIPELINE_HTML, height=1520, scrolling=True)
except Exception:
    st.warning("The animated pipeline could not be rendered. Showing a static workflow instead.")
    render_static_fallback()
