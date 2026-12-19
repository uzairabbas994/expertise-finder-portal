"""VIEW: Renders hero, 3-card portal with hover effects, auth-gated workload, upload flow, and support results."""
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
    st.markdown(
        """
        <style>
        /* Make the 3 portal card buttons taller, roomier, with smooth hover shadow */
        div[data-testid="stHorizontalBlock"] .stButton > button {
            min-height: 92px;
            padding: 18px 20px;
            border-radius: 14px;
            font-size: 1.05rem;
            font-weight: 600;
            letter-spacing: 0.2px;
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22);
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
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    inject_custom_css()
    _inject_portal_card_css()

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


def render_portal_cards() -> str | None:
    if "active_portal_mode" not in st.session_state:
        st.session_state["active_portal_mode"] = None

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        is_support = st.session_state["active_portal_mode"] == "support"
        if st.button(
            "🛠️ Technical Support",
            use_container_width=True,
            type="primary" if is_support else "secondary",
            key="card_support",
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
            key="card_upload",
        ):
            st.session_state["active_portal_mode"] = "upload"
            st.rerun()
        st.caption("Authorized staff can upload Word (.docx), PDF, or CSV support docs.")

    with col3:
        is_workload = st.session_state["active_portal_mode"] == "workload"
        if st.button(
            "📊 Team Workload & Availability",
            use_container_width=True,
            type="primary" if is_workload else "secondary",
            key="card_workload",
        ):
            st.session_state["active_portal_mode"] = "workload"
            st.rerun()
        st.caption("Verify your name & designation to view live team workload.")

    if st.session_state["active_portal_mode"] is not None:
        st.divider()

    return st.session_state["active_portal_mode"]


def render_workload_section(staff_df) -> None:
    st.subheader("📊 Team Workload & Availability")

    if st.session_state.get("workload_verified", False):
        user_label = st.session_state.get("workload_verified_user", "Authorized user")
        c_info, c_lock = st.columns([4, 1])
        with c_info:
            st.success(f"Access granted for **{user_label}**.")
        with c_lock:
            if st.button("Lock View", use_container_width=True, key="lock_workload_btn"):
                st.session_state["workload_verified"] = False
                st.session_state.pop("workload_verified_user", None)
                st.rerun()

        if staff_df is not None and not staff_df.empty:
            render_workload_widget(staff_df)
        else:
            st.info("No team workload data found in staff.csv.")
        return

    st.write(
        "Verify your identity against `staff.csv` to view team workload and availability."
    )
    with st.form("workload_verify_form", clear_on_submit=False):
        name = st.text_input("User Name", placeholder="e.g., Ali Raza", key="wl_name")
        designation = st.text_input(
            "Designation / Department",
            placeholder="e.g., Network (or VoIP Engineer if in designation column)",
            key="wl_role",
        )
        submitted = st.form_submit_button("Verify & View Workload", type="primary")

    if submitted:
        is_valid, msg = verify_uploader_from_staff(staff_df, name, designation)
        if not is_valid:
            show_error_popup(msg)
            return

        st.session_state["workload_verified"] = True
        st.session_state["workload_verified_user"] = msg.replace("Verified ", "").rstrip(".")
        st.rerun()


def render_header() -> None:
    st.title("🔎 IT Support & Expertise Finder")
    st.caption("Demo with made-up data. Suggestions only; a person decides.")


def render_upload_section(staff_df, guides_dir: Path | None = None) -> None:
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

            if guides_dir is not None:
                save_guide_to_folder(
                    guides_dir=guides_dir,
                    title_or_filename=uploaded_file.name,
                    content=extracted_text,
                    ext="md",
                )
                st.cache_resource.clear()

            st.success(f"{msg} Uploaded **{uploaded_file.name}** into active knowledge base!")
        except Exception as e:  # noqa: BLE001
            show_error_popup(f"Could not read '{uploaded_file.name}': {e}")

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
