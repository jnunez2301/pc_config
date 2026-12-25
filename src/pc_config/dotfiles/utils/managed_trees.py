"""Folders of ``machine/`` that mirror the home folder."""

from pathlib import Path

from ...shared.files.model.constant import TEMPLATE_SUFFIX
from ...shared.setup.model.paths import Paths


def managed_trees(paths: Paths) -> tuple[Path, Path]:
    """Return the public and the private files that are kept in step."""
    return paths.machine / "home", paths.local / "home"


def seed_tree(paths: Paths) -> Path:
    """Return the files that are only copied when missing."""
    return paths.machine / "home-seed"


def file_key(source: Path, tree: Path) -> str:
    """Name a file by its place in the home folder."""
    return str(source.relative_to(tree)).removesuffix(TEMPLATE_SUFFIX)
