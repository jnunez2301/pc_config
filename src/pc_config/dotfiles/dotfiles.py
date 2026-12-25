"""Files of the home folder, public and private."""

from pathlib import Path

from ..shared.files.utils.managed_file import ensure_file, files_in, live_path
from ..shared.files.utils.table import read_list
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from .utils.managed_trees import file_key, managed_trees, seed_tree

_AUTOSTART = "config/autostart.txt"


def dotfile_items(paths: Paths) -> tuple[Item, ...]:
    """List the files and the applications that start at login."""
    groups = [("Files", tree) for tree in managed_trees(paths)]
    groups.append(("Starting point, only when missing", seed_tree(paths)))
    files = tuple(
        Item(file_key(source, tree), f"~/{file_key(source, tree)}", group)
        for group, tree in groups
        for source in files_in(tree)
    )
    names = read_list(paths.machine / _AUTOSTART)
    return files + tuple(
        Item(_autostart_key(name), name, "Start at login") for name in names
    )


def apply_dotfiles(context: Context) -> None:
    """Write the files that differ."""
    for tree in managed_trees(context.paths):
        for source in files_in(tree):
            if context.wants(file_key(source, tree)):
                ensure_file(context, source, live_path(context, source, tree))
    _seed(context)
    for name in read_list(context.paths.machine / _AUTOSTART):
        if context.wants(_autostart_key(name)):
            _ensure_autostart(context, name)
    if not context.paths.local.is_dir():
        context.report.note(
            "no machine/local/ folder: git identity, SSH hosts, DNS and wallpaper were skipped"
            " (see README, Private settings)"
        )
    _note_missing_keys(context)


def _autostart_key(name: str) -> str:
    """Name an autostart item apart from the files."""
    return f"autostart:{name}"


def _seed(context: Context) -> None:
    """Provide files that the applications rewrite themselves, once."""
    tree = seed_tree(context.paths)
    for source in files_in(tree):
        if not context.wants(file_key(source, tree)):
            continue
        target = live_path(context, source, tree)
        if target.exists():
            context.report.ok(f"{context.paths.shown(target)} (exists, not managed)")
        else:
            ensure_file(context, source, target)


def _ensure_autostart(context: Context, name: str) -> None:
    """Start an installed application at login."""
    source = context.paths.root / "usr/share/applications" / f"{name}.desktop"
    if source.is_file():
        ensure_file(context, source, context.paths.config / "autostart" / source.name)
    else:
        context.report.skip(f"autostart {name} (not installed)")


def _note_missing_keys(context: Context) -> None:
    """Point out the SSH keys that the configuration expects."""
    config = context.paths.home / ".ssh/config"
    if not config.is_file():
        return
    words = [line.split() for line in config.read_text(encoding="utf-8").splitlines()]
    keys = {w[1] for w in words if len(w) == 2 and w[0].lower() == "identityfile"}
    for key in sorted(keys):
        if not Path(key.replace("~", str(context.paths.home), 1)).is_file():
            context.report.note(
                f"SSH key {key} is missing: copy it from the old machine or create one"
                " with ssh-keygen"
            )
