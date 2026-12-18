from pathlib import Path
import streamlit as st

from models.doc_uploader import extract_uploaded_text, verify_uploader_from_staff
from models.guide_writer import save_guide_to_folder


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
