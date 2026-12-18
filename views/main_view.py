"""VIEW: everything the user sees (Streamlit). No business logic here."""
import streamlit as st
from views.styles import inject_custom_css
from views.widgets import render_workload_widget
from models.schemas import SupportResult, UserRequest

# 1. Inject responsive CSS & animations
inject_custom_css()

#2. Hero header
def render_hero_and_workload(staff_df) -> None:
    inject_custom_css()

    st.markdown(
        """
        <div class="hero-card">
          <div class="hero-badge">Pak Angels Cohort 12 • Zero-Cost AI Portal</div>
          <h1>Internal Expertise Finder &amp; Support Assistant</h1>
          <p>Describe an IT issue or new project to get step-by-step troubleshooting, the best-matched specialist + backup based on live workload, and a ready-to-send escalation email.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if staff_df is not None and not staff_df.empty:
        with st.expander("View Team Workload & Availability (Interactive)", expanded=False):
            render_workload_widget(staff_df)

def render_header():
    st.title("🔎 IT Support & Expertise Finder")
    st.caption("Demo with made-up data. Suggestions only; a person decides.")


def read_user_input(samples: dict):
    """Show the form. Returns a UserRequest when the user clicks Find, otherwise None."""
    choice = st.selectbox("Sample requests", list(samples.keys()))
    text = st.text_area("Describe your issue or project", value=samples[choice], height=120)
    col1, col2 = st.columns(2)
    name = col1.text_input("Your name (optional)")
    department = col2.text_input("Department / location (optional)")
    error_message = st.text_input("Exact error message or code (if any)")

    if st.button("Find"):
        return UserRequest(text=text, name=name, department=department, error_message=error_message)
    return None


def render_result(result: SupportResult):
    st.markdown(result.guidance)
    if result.email:
        st.subheader("📧 Email to IT Support")
        try:
            st.code(result.email, language=None, wrap_lines=True)
        except TypeError:  # older Streamlit versions
            st.text_area("Email", result.email, height=320)
        st.caption("Use the copy icon. Delete any step you did not actually try before sending.")


def render_warning(message: str):
    st.warning(message)


def render_error(message: str):
    st.error(message)
