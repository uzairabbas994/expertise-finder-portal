"""MODEL HELPER: Verify uploader against staff.csv and parse .docx, .pdf, or .csv docs."""
from io import BytesIO
import pandas as pd


def verify_uploader_from_staff(
    staff_df: pd.DataFrame,
    name: str,
    designation_or_dept: str,
) -> tuple[bool, str]:
    clean_name = (name or "").strip().lower()
    clean_role = (designation_or_dept or "").strip().lower()

    if not clean_name or not clean_role:
        return False, "Please enter both your Name and Designation / Department."

    if staff_df is None or staff_df.empty:
        return False, "Staff directory is empty; cannot verify user."

    names = staff_df["name"].astype(str).str.strip().str.lower()
    depts = staff_df["department"].astype(str).str.strip().str.lower()
    has_designation = "designation" in staff_df.columns
    designations = (
        staff_df["designation"].astype(str).str.strip().str.lower()
        if has_designation
        else pd.Series([""] * len(staff_df), index=staff_df.index)
    )

    matched_rows = staff_df[names == clean_name]
    if matched_rows.empty:
        return False, f"User '{name.strip()}' was not found in staff.csv."

    for idx in matched_rows.index:
        dept_val = depts.loc[idx]
        desig_val = designations.loc[idx]
        if clean_role == dept_val or (desig_val and clean_role == desig_val):
            return (
                True,
                f"Verified {staff_df.loc[idx, 'name']} ({staff_df.loc[idx, 'department']}).",
            )

    expected = ", ".join(
        sorted(
            {
                d
                for d in list(designations.loc[matched_rows.index])
                + list(depts.loc[matched_rows.index])
                if d
            }
        )
    )
    return (
        False,
        f"'{designation_or_dept.strip()}' does not match '{name.strip()}' "
        f"(expected: {expected}).",
    )


def extract_uploaded_text(uploaded_file) -> str:
    ext = (
        uploaded_file.name.rsplit(".", 1)[-1].lower()
        if "." in uploaded_file.name
        else ""
    )

    if ext == "csv":
        df = pd.read_csv(uploaded_file)
        return df.to_csv(index=False)

    if ext == "docx":
        from docx import Document

        doc = Document(BytesIO(uploaded_file.getvalue()))
        parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts)

    if ext == "pdf":
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(uploaded_file.getvalue()))
        pages = [(page.extract_text() or "").strip() for page in reader.pages]
        return "\n\n".join(p for p in pages if p)

    raise ValueError("Unsupported file format. Please upload a .docx, .pdf, or .csv file.")
