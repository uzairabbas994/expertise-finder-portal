"""VIEW: Renders the UI cards, upload flow, header, and interactive workload."""
import streamlit as st

from models.doc_uploader import extract_uploaded_text, verify_uploader_from_staff
from views.styles import inject_custom_css
from views.widgets import render_workload_widget
from models.schemas import SupportResult, UserRequest
from pathlib import Path
from models.guide_writer import save_guide_to_folder



@st.dialog("Verification Failed")
def show_error_popup(message: str) -> None:
    st.error(message)
    st.caption(
        "Tip: Enter a valid Name and Department (or Designation) exactly as listed in staff.csv."
    )
    if st.button("Close", use_container_width=True):
        st.rerun()

# Inside render_upload_section(staff_df, guides_dir: Path):
if st.button("💾 Save Extracted Guide to guides/ Folder"):
    saved_path = save_guide_to_folder(
        guides_dir=guides_dir,
        title_or_filename=uploaded_file.name,
        content=extracted_text,
        ext="md",
    )
    st.cache_resource.clear()
    st.success(f"Saved guide to `{saved_path.relative_to(saved_path.parent.parent)}` and refreshed knowledge base.")
    st.rerun()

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


def render_portal_cards() -> str:
    if "active_portal_mode" not in st.session_state:
        st.session_state["active_portal_mode"] = "support"

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        is_support = st.session_state["active_portal_mode"] == "support"
        if st.button(
            "🛠️ Technical Support",
            use_container_width=True,
            type="primary" if is_support else "secondary",
        ):
            st.session_state["active_portal_mode"] = "support"
            st.rerun()
        st.caption("Troubleshooting guides, expertise finder, and escalation email.")

    with col2:
        is_upload = st.session_state["active_portal_mode"] == "upload"
        if st.button(
            "📄 Upload Support Document",
            use_container_width=True,
            type="primary" if is_upload else "secondary",
        ):
            st.session_state["active_portal_mode"] = "upload"
            st.rerun()
        st.caption("Authorized staff can upload Word (.docx), PDF, or CSV support docs.")

    st.divider()
    return st.session_state["active_portal_mode"]


def render_header() -> None:
    st.title("🔎 IT Support & Expertise Finder")
    st.caption("Demo with made-up data. Suggestions only; a person decides.")


def render_upload_section(staff_df) -> None:
    st.subheader("📄 Upload Support Document")
    st.write(
        "Verify your identity against `staff.csv` before uploading a new support document "
        "(`.docx`, `.pdf`, or `.csv`)."
    )

    with st.form("upload_doc_form", clear_on_submit=False):
        name = st.text_input("User Name", placeholder="e.g., Sara Khan")
        designation = st.text_input(
            "Designation / Department",
            placeholder="e.g., Network (or VoIP Engineer if in designation column)",
        )
        uploaded_file = st.file_uploader(
            "Support Document",
            type=["docx", "pdf", "csv"],
        )
        submitted = st.form_submit_button("Verify & Upload", type="primary")

    if submitted:
        is_valid, msg = verify_uploader_from_staff(staff_df, name, designation)
        if not is_valid:
            show_error_popup(msg)
            return

        if uploaded_file is None:
            show_error_popup("Please attach a .docx, .pdf, or .csv file before uploading.")
            return

        try:
            extracted_text = extract_uploaded_text(uploaded_file)
            if not extracted_text.strip():
                show_error_popup("The uploaded file appears to be empty or unreadable.")
                return

            docs = st.session_state.setdefault("uploaded_docs", {})
            docs[uploaded_file.name] = extracted_text
            st.success(f"{msg} Uploaded **{uploaded_file.name}** into active knowledge base!")
        except Exception as e:  # noqa: BLE001
            show_error_popup(f"Could not read '{uploaded_file.name}': {e}")

    # Show currently active uploaded documents in this session
    active_docs = st.session_state.get("uploaded_docs", {})
    if active_docs:
        st.markdown("#### Active Uploaded Documents (Current Session)")
        for fname, content in active_docs.items():
            with st.expander(f"📎 {fname} ({len(content)} chars)"):
                st.text(content[:1000] + ("..." if len(content) > 1000 else ""))


def read_user_input(samples: dict[str, str]) -> UserRequest | None:
    sample_choice = st.selectbox("Quick sample request", list(samples.keys()))
    default_text = samples.get(sample_choice, "")

    with st.form("support_request_form"):
        name = st.text_input("Your Name", placeholder="e.g., Uzair Abbas")
        department = st.text_input("Department / Location", placeholder="e.g., IT / Islamabad")
        error_message = st.text_input("Error Message (if any)", placeholder="none")
        text = st.text_area(
            "Describe your IT issue or new project",
            value=default_text,
            height=120,
            placeholder="Describe what happened or what project you need to plan...",
        )
        submitted = st.form_submit_button("Get Guidance", type="primary")

    if not submitted:
        return None

    return UserRequest(
        name=name.strip(),
        department=department.strip(),
        error_message=error_message.strip(),
        text=text.strip(),
    )


def render_result(result: SupportResult) -> None:
    tab1, tab2 = st.tabs(["📋 Guidance & Checklist", "✉️ Escalation Email"])

    with tab1:
        st.markdown(result.guidance)
        st.download_button(
            label="Download Guidance (.md)",
            data=result.guidance,
            file_name="it_support_guidance.md",
            mime="text/markdown",
        )

    with tab2:
        if result.email:
            st.code(result.email, language="text")
            st.download_button(
                label="Download Escalation Email (.txt)",
                data=result.email,
                file_name="escalation_email.txt",
                mime="text/plain",
            )
        else:
            st.info("No separate escalation email section was generated.")


def render_warning(message: str) -> None:
    st.warning(message)


def render_error(message: str) -> None:
    st.error(message)
