"""MODEL: loads the knowledge (staff, projects, checklists, guides, extra data docs, prompt template) from files."""
from dataclasses import dataclass
import json
from pathlib import Path

import pandas as pd


@dataclass
class KnowledgeBase:
    staff: pd.DataFrame
    projects: pd.DataFrame
    guides_text: str
    prompt_template: str
    checklists_text: str = ""

    def staff_csv(self) -> str:
        return self.staff.to_csv(index=False)

    def projects_csv(self) -> str:
        return self.projects.to_csv(index=False)


def _read_guides(guides_dir: Path) -> str:
    files = sorted(list(guides_dir.glob("*.md")) + list(guides_dir.glob("*.txt")))
    if not files:
        raise FileNotFoundError(f"No guide files found in {guides_dir.name}/")
    return "\n\n".join(f.read_text(encoding="utf-8").strip() for f in files)


def _read_extra_data_docs(data_dir: Path) -> str:
    """Read any additional .docx, .pdf, .md, .txt, or .csv files placed in data/."""
    skip_files = {"staff.csv", "projects.csv", "tech_checklists.json"}
    parts = []

    for f in sorted(data_dir.iterdir()):
        if not f.is_file() or f.name in skip_files:
            continue

        ext = f.suffix.lower()
        try:
            if ext in {".md", ".txt"}:
                text = f.read_text(encoding="utf-8").strip()
            elif ext == ".csv":
                text = pd.read_csv(f).to_csv(index=False).strip()
            elif ext == ".docx":
                from docx import Document

                doc = Document(f)
                lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
                for table in doc.tables:
                    for row in table.rows:
                        row_text = " | ".join(
                            cell.text.strip() for cell in row.cells if cell.text.strip()
                        )
                        if row_text:
                            lines.append(row_text)
                text = "\n".join(lines).strip()
            elif ext == ".pdf":
                from pypdf import PdfReader

                reader = PdfReader(f)
                pages = [(page.extract_text() or "").strip() for page in reader.pages]
                text = "\n\n".join(p for p in pages if p).strip()
            else:
                continue

            if text:
                parts.append(f"### {f.name}\n{text}")
        except Exception as e:  # noqa: BLE001
            parts.append(f"### {f.name}\n[Could not read file: {e}]")

    return "\n\n".join(parts)


def _read_checklists(checklists_file: Path) -> str:
    if not checklists_file.exists():
        return "No additional technology checklists provided."
    data = json.loads(checklists_file.read_text(encoding="utf-8"))
    return json.dumps(data, indent=2)


def load_knowledge_base(
    data_dir: Path,
    guides_dir: Path,
    prompt_file: Path,
    checklists_file: Path | None = None,
) -> KnowledgeBase:
    resolved_checklists = checklists_file or (data_dir / "tech_checklists.json")
    guides_text = _read_guides(guides_dir)
    extra_data_text = _read_extra_data_docs(data_dir)
    if extra_data_text:
        guides_text = f"{guides_text}\n\n--- ADDITIONAL DATA DOCUMENTS ---\n{extra_data_text}"

    return KnowledgeBase(
        staff=pd.read_csv(data_dir / "staff.csv"),
        projects=pd.read_csv(data_dir / "projects.csv"),
        guides_text=guides_text,
        prompt_template=prompt_file.read_text(encoding="utf-8"),
        checklists_text=_read_checklists(resolved_checklists),
    )
