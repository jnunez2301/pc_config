"""zsh as login shell, with Oh My Zsh and its plugins."""

import os
import pwd
import tempfile
from pathlib import Path

from ..shared.command.model.command_error import CommandError
from ..shared.setup.model.context import Context
from ..shared.setup.model.paths import Paths
from .model.constant import CLONES, FALLBACK_FOLDER, NO_QUESTIONS, ZSH


def apply_shell(context: Context) -> None:
    """Install Oh My Zsh and make zsh the login shell."""
    for url, folder in CLONES:
        _ensure_clone(context, url, context.paths.home / folder)
    user = pwd.getpwuid(os.getuid())
    if user.pw_shell == ZSH:
        context.report.ok("login shell zsh")
    else:
        context.report.change(
            "make zsh the login shell",
            lambda: context.runner.run("sudo", "usermod", "-s", ZSH, user.pw_name),
        )


def fallback_archive(paths: Paths, url: str) -> Path:
    """Return the copy of a repository that is kept in case it disappears."""
    return paths.machine / FALLBACK_FOLDER / f"{Path(url).name}.tar.gz"


def _ensure_clone(context: Context, url: str, path: Path) -> None:
    """Clone a repository into the home folder once."""
    if path.is_dir():
        context.report.ok(context.paths.shown(path))
    else:
        context.report.change(f"clone {url}", lambda: _clone(context, url, path))


def _clone(context: Context, url: str, path: Path) -> None:
    """Clone a repository, or unpack the copy if that is not possible."""
    clone = ("git", "clone", "--quiet", "--depth=1", url, str(path))
    try:
        context.runner.run(*clone, env=NO_QUESTIONS)
    except CommandError:
        _unpack(context, fallback_archive(context.paths, url), path)
        context.report.note(
            f"{url} could not be cloned: installed the copy in machine/fallback, which"
            f" does not update itself. To try again, delete {context.paths.shown(path)}"
        )


def _unpack(context: Context, archive: Path, path: Path) -> None:
    """Unpack an archive aside first, so that a failure leaves no half folder."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        unpacked = Path(folder) / path.name
        unpacked.mkdir()
        context.runner.run("tar", "-xzf", str(archive), "-C", str(unpacked))
        unpacked.rename(path)
