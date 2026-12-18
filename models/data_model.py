"""MODEL: loads the knowledge (staff, projects, guides, prompt template) from files."""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass
class KnowledgeBase:
    staff: pd.DataFrame
    projects: pd.DataFrame
    guides_text: str
    prompt_template: str

    def staff_csv(self) -> str:
        return self.staff.to_csv(index=False)

    def projects_csv(self) -> str:
        return self.projects.to_csv(index=False)


def _read_guides(guides_dir: Path) -> str:
    files = sorted(list(guides_dir.glob("*.md")) + list(guides_dir.glob("*.txt")))
    if not files:
        raise FileNotFoundError(f"No guide files found in {guides_dir.name}/")
    return "\n\n".join(f.read_text(encoding="utf-8").strip() for f in files)


def load_knowledge_base(data_dir: Path, guides_dir: Path, prompt_file: Path) -> KnowledgeBase:
    return KnowledgeBase(
        staff=pd.read_csv(data_dir / "staff.csv"),
        projects=pd.read_csv(data_dir / "projects.csv"),
        guides_text=_read_guides(guides_dir),
        prompt_template=prompt_file.read_text(encoding="utf-8"),
    )
