from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from html import escape

import pandas as pd
import streamlit as st

from webapp import ui


def get_project_root() -> Path:
    """Return the absolute path to the project root directory."""
    return Path(__file__).resolve().parent.parent


def get_results_dir() -> Path:
    """Return the absolute path to the results/runs directory."""
    return get_project_root() / "results" / "runs"


def load_json(path: Path) -> dict[str, Any] | None:
    """Safely load JSON, returning None if missing or invalid."""
    if not path.is_file():
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError:
        return None


def load_csv(path: Path) -> pd.DataFrame | None:
    """Safely load CSV into a pandas DataFrame, returning None if missing."""
    if not path.is_file():
        return None
    try:
        return pd.read_csv(path)
    except Exception:
        return None


def safe_metric_value(metrics: dict[str, Any], possible_keys: list[str], default: Any = "N/A") -> Any:
    """Return the first found key in metrics from possible_keys, or default."""
    for key in possible_keys:
        if key in metrics:
            return metrics[key]
    return default


def render_metric_card(label: str, value: Any, help_text: str | None = None) -> None:
    """Render a glass metric card."""
    ui.render_kpi_card(label, value, help_text)


def render_section_header(title: str, subtitle: str | None = None) -> None:
    """Render a glass page header."""
    ui.render_page_header(title, subtitle or "")


def filter_dataframe(df: pd.DataFrame, filter_columns: list[str]) -> pd.DataFrame:
    """Add multi-select filters for specified columns and return filtered DataFrame."""
    filtered = df.copy()
    applicable = [c for c in filter_columns if c in filtered.columns]
    if not applicable:
        return filtered

    st.markdown("##### Filters")
    cols = st.columns(min(len(applicable), 4))

    for i, col in enumerate(applicable):
        unique_vals = sorted(filtered[col].dropna().unique(), key=str)
        if not unique_vals:
            continue
        with cols[i % len(cols)]:
            selected = st.multiselect(
                f"Filter by **{col}**",
                options=unique_vals,
                default=[],
                key=f"filter_{col}_{id(df)}",
            )
        if selected:
            filtered = filtered[filtered[col].isin(selected)]
    return filtered


def render_download_button(path: Path, label: str | None = None, mime: str | None = None) -> None:
    """Render a download button if the file exists."""
    if not path.is_file():
        return
    name = path.name
    label = label or f"Download {name}"

    if mime is None:
        if path.suffix == ".json":
            mime = "application/json"
        elif path.suffix == ".html":
            mime = "text/html"
        else:
            mime = "text/csv"

    try:
        data = path.read_bytes()
        st.download_button(label=label, data=data, file_name=name, mime=mime)
    except Exception as e:
        st.error(f"Failed to read file for download: {e}")


def render_missing_file_warning(path: Path | str) -> None:
    """Show a warning that a file is missing."""
    st.warning(f"`{path}` not found in results folder.")


def get_status_badge_color(status: str) -> str:
    """Return a color for a given status or severity."""
    s = status.lower()
    if s == "verified":
        return "green"
    if s == "target remains":
        return "orange"
    if s == "regression":
        return "red"
    if "invalid" in s:
        return "red"
    if s == "needs review":
        return "blue"
    if s == "high":
        return "red"
    if s == "medium":
        return "orange"
    if s == "low":
        return "blue"
    return "grey"


def render_status_badge(status: str) -> str:
    """Return HTML for a styled status badge."""
    color = get_status_badge_color(status)
    return (
        f'<span style="background-color: {color}; color: white; padding: 0.24em 0.68em; '
        f'border-radius: 999px; font-size: 0.82em; font-weight: 800;">{escape(status)}</span>'
    )


def render_sidebar() -> None:
    """Sidebar branding is rendered once in app.py."""
    return None
