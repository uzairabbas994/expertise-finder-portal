"""MODEL HELPER: Save or export troubleshooting guides into the guides/ folder."""
from pathlib import Path
import re


def _safe_slug(filename: str) -> str:
    stem = Path(filename).stem.lower()
    slug = re.sub(r"[^a-z0-9]+", "_", stem).strip("_")
    return slug or "custom_guide"


def save_guide_to_folder(
    guides_dir: Path,
    title_or_filename: str,
    content: str,
    ext: str = "md",
) -> Path:
    guides_dir.mkdir(parents=True, exist_ok=True)
    clean_ext = ext.lstrip(".").lower()
    if clean_ext not in {"md", "txt"}:
        clean_ext = "md"

    target = guides_dir / f"{_safe_slug(title_or_filename)}.{clean_ext}"
    body = content.strip()
    if not body:
        raise ValueError("Guide content cannot be empty.")

    if clean_ext == "md" and not body.startswith("#"):
        heading = title_or_filename.replace("_", " ").replace("-", " ").strip().upper()
        body = f"# {heading}\n\n{body}"

    target.write_text(body + "\n", encoding="utf-8")
    return target
