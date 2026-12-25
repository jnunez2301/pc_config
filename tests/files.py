"""Creation of files for tests."""

from pathlib import Path


def write(path: Path, text: str = "", mode: int = 0o644) -> Path:
    """Create a file and its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)
    return path
