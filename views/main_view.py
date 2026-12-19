"""VIEW: Renders hero, 3-card portal with hover effects, auth-gated workload cards, upload flow, and support results."""
from pathlib import Path
import streamlit as st

from models.doc_uploader import extract_uploaded_text, verify_uploader_from_staff
from models.guide_writer import save_guide_to_folder
from models.schemas import SupportResult, UserRequest
from views.styles import inject_custom_css
from views.widgets import render_workload_widget


@st.dialog("Verification Failed")
def show_error_popup(message: str) -> None:
    st.error(message)
    st.caption(
        "Tip: Enter a valid Name and Department (or Designation) exactly as listed in staff.csv."
    )
    if st.button("Close", use_container_width=True):
        st.rerun()


def _inject_portal_card_css() -> None:
    css = "\n".join(
        line.strip()
        for line in """
<style>
html, body, [class*="css"] {
    font-size: 15.5px;
}
div[data-testid="stWidgetLabel"] label,
div[data-testid="stWidgetLabel"] p {
    font-size: 0.98rem !important;
    font-weight: 600 !important;
}
.portal-card-sub {
    font-size: 0.92rem;
    color: #94a3b8;
    margin-top: 6px;
    line-height: 1.35;
}
div[data-testid="stHorizontalBlock"] .stButton > button {
    min-height: 92px;
    padding: 18px 20px;
    border-radius: 14px;
    font-size: 1.08rem;
    font-weight: 600;
    letter-spacing: 0.2px;
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.24);
}
div[data-testid="stHorizontalBlock"] .stButton > button:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 26px rgba(37, 99, 235, 0.35);
    border-color: rgba(96, 165, 250, 0.85);
}
div[data-testid="stHorizontalBlock"] .stButton > button:active {
    transform: translateY(-1px);
    box-shadow: 0 6px 14px rgba(37, 99, 235, 0.28);
}
.workload-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    margin-top: 10px;
}
@media (max-width: 900px) {
    .workload-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
@media (max-width: 600px) {
    .workload-grid {
        grid-template-columns: 1fr;
    }
}
.wl-card {
    background: rgba(15, 23, 42, 0.88);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
}
.wl-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 4px;
}
.wl-name {
    font-size: 1.08rem;
    font-weight: 700;
    color: #f8fafc;
}
.wl-badge {
    font-size: 0.88rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}
.wl-meta {
    font-size: 0.9rem;
    color: #94a3b8;
    margin-bottom: 12px;
}
.wl-bar-bg {
    width: 100%;
    height: 7px;
    background: rgba(51, 65, 85, 0.85);
    border-radius: 999px;
    overflow: hidden;
    margin-bottom: 10px;
}
.wl-bar-fill {
    height: 100%;
    border-radius: 999px;
}
.wl-status {
    font-size: 0.92rem;
    font-weight: 600;
}
</style>
""".splitlines()
        if line.strip()
    )
    st.markdown(css, unsafe_allow_html=True)


def render_hero() -> None:
    inject_custom_css()
    _inject_portal_card_css()

    hero_html = "\n".join(
        line.strip()
        for line in """
<div class="hero-card">
<div class="hero-badge">Pak Angels Cohort 12 • Zero-Cost AI Portal</div>
<h1>Internal Expertise Finder &amp; Support Assistant</h1>
<p>Describe an IT issue or new project to get step-by-step troubleshooting, the best-matched specialist + backup based on live workload, and a ready-to-send escalation email.</p>
</div>
""".splitlines()
        if line.strip()
    )
    st.markdown(hero_html, unsafe_allow_html=True)


def render_portal_cards() -> str | None:
    if "active_portal_mode" not in st.session_state:
        st.session_state["active_portal_mode"] = None

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        is_support = st.session_state["active_portal_mode"] == "support"
        if st.button(
