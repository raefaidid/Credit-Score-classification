"""Screenshot-mode and watermark helpers shared by every page."""

from __future__ import annotations

from collections.abc import Mapping

import streamlit as st

from credit_score import config


def is_screenshot(params: Mapping[str, str] | None = None) -> bool:
    """Return True when the page was opened with ?screenshot=1."""
    values = st.query_params if params is None else params
    return str(values.get("screenshot", "0")) == "1"


def watermark_css(text: str) -> str:
    """CSS for the fixed team watermark used in screenshots and exports."""
    return f"""
<style>
.team-watermark {{
    position: fixed;
    right: 1.25rem;
    bottom: 0.75rem;
    z-index: 9999;
    font-size: 0.8rem;
    letter-spacing: 0.08em;
    color: rgba(23, 32, 42, 0.38);
    pointer-events: none;
    user-select: none;
}}
.team-watermark::after {{
    content: "{text}";
}}
</style>
"""


def watermark_html() -> str:
    return '<div class="team-watermark" aria-label="team watermark"></div>'


def screenshot_chrome_css() -> str:
    """Hide the sidebar, toolbar, header and footer in screenshot mode."""
    return """
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="stHeader"] { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }
.block-container { padding-top: 1.25rem !important; padding-bottom: 1rem !important; }
</style>
"""


def apply_page_chrome() -> None:
    """Inject the watermark and, when requested, the screenshot-mode CSS."""
    st.markdown(watermark_css(config.TEAM_WATERMARK), unsafe_allow_html=True)
    st.markdown(watermark_html(), unsafe_allow_html=True)
    if is_screenshot():
        st.markdown(screenshot_chrome_css(), unsafe_allow_html=True)
        st.markdown(
            '<a href="?screenshot=0" style="font-size:0.8rem">Exit screenshot mode</a>',
            unsafe_allow_html=True,
        )


def render_sidebar() -> None:
    """Shared sidebar. It is hidden automatically in screenshot mode."""
    if is_screenshot():
        return
    with st.sidebar:
        st.header("Credit Score Explorer")
        st.caption("Kaggle credit-score classification dataset")
        st.caption(f"Seed: {config.SEED}")
        st.toggle("Quick preview (20k rows)", key="quick_preview")
        st.markdown("[Screenshot mode](?screenshot=1)")
        st.caption("Group watermark: GROUP_4")
