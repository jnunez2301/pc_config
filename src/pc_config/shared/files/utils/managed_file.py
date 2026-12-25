"""Files whose content comes from the repository."""

import logging
import os
import shutil
from pathlib import Path

from ...setup.model.context import Context
from ..model.constant import (
    EXECUTABLE,
    HOME_MARKER,
    OWNER_ONLY,
    OWNER_ONLY_FOLDER,
    READABLE,
    SSH_FOLDER,
    TEMPLATE_SUFFIX,
)

logger = logging.getLogger(__name__)


def live_path(context: Context, source: Path, tree: Path) -> Path:
    """Return where a file of ``tree`` belongs in the home folder."""
    relative = str(source.relative_to(tree)).removesuffix(TEMPLATE_SUFFIX)
    return context.paths.home / relative


def files_in(tree: Path) -> list[Path]:
    """Return every file under a folder, which may not exist."""
    return sorted(path for path in tree.rglob("*") if path.is_file())


def same_content(path: Path, content: bytes) -> bool:
    """Tell whether a file exists with exactly this content."""
    return path.is_file() and path.read_bytes() == content


def ensure_file(context: Context, source: Path, destination: Path) -> None:
    """Make a file of the user match the repository."""
    content = source.read_bytes()
    if source.suffix == TEMPLATE_SUFFIX:
        content = content.replace(HOME_MARKER, os.fsencode(context.paths.home))
    shown = context.paths.shown(destination)
    if same_content(destination, content):
        context.report.ok(shown)
        return
    mode = EXECUTABLE if os.access(source, os.X_OK) else READABLE
    context.report.change(
        f"write {shown}", lambda: _write(context, destination, content, mode)
    )


def ensure_root_file(context: Context, source: Path, destination: Path) -> bool:
    """Make a system file match the repository, and tell whether it differed."""
    if same_content(destination, source.read_bytes()):
        context.report.ok(str(destination))
        return False
    install = ("sudo", "install", "-D", "-m", f"{READABLE:o}", "-o", "root")
    context.report.change(
        f"write {destination}",
        lambda: context.runner.run(
            *install, "-g", "root", str(source), str(destination)
        ),
    )
    return True


def back_up(context: Context, path: Path) -> None:
    """Keep a copy of a file that is about to be replaced."""
    if not path.exists():
        return
    copy = context.paths.backup / path.relative_to(path.anchor)
    copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, copy)
    logger.info("Backed up %s to %s", path, copy)


def _write(context: Context, path: Path, content: bytes, mode: int) -> None:
    """Replace a file in one step, so that a failure never leaves half of it."""
    back_up(context, path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_relative_to(context.paths.home / SSH_FOLDER):
        mode = OWNER_ONLY
        path.parent.chmod(OWNER_ONLY_FOLDER)
    unfinished = path.with_name(f"{path.name}.pc-config")
    unfinished.touch(mode)
    unfinished.write_bytes(content)
    unfinished.chmod(mode)
    unfinished.replace(path)
