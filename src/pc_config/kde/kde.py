"""Theme, wallpaper, settings and global shortcuts of KDE."""

from ..shared.files.utils.table import read_sections, read_table, split_row
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from .model.constant import KWIN_SERVICE
from .model.setting import Setting
from .model.shortcut import Shortcut
from .utils.appearance import ensure_theme, ensure_wallpaper, wallpapers
from .utils.plasma_session import in_plasma
from .utils.settings import ensure_setting
from .utils.shortcuts import ensure_shortcut

_SETTINGS = "config/kde/settings.conf"
_SHORTCUTS = "config/kde/shortcuts.conf"


def kde_items(paths: Paths) -> tuple[Item, ...]:
    """List the appearance, the blocks of settings and the shortcuts."""
    appearance = [Item("theme", "Fedora dark theme", "Appearance")]
    if wallpapers(paths):
        appearance.append(Item("wallpaper", "Wallpaper", "Appearance"))
    settings = (
        Item(f"settings:{section.title}", section.title, "Settings")
        for section in read_sections(paths.machine / _SETTINGS)
    )
    shortcuts = (
        Item(_shortcut_key(entry), f"{entry.keys}: {entry.description}", "Shortcuts")
        for entry in _shortcuts(paths)
    )
    return (*appearance, *settings, *shortcuts)


def apply_kde(context: Context) -> None:
    """Make the desktop match the repository."""
    if not context.runner.exists("kwriteconfig6"):
        context.report.note("KDE Plasma is not installed: skipping its settings")
        return
    live = in_plasma(context)
    if not live:
        context.report.note(
            "not inside a Plasma session: log in and run"
            " './pc apply kde panels display audio' to finish"
        )
    if context.wants("theme"):
        ensure_theme(context, live=live)
    _apply_settings(context, live=live)
    if context.wants("wallpaper"):
        ensure_wallpaper(context, live=live)


def _apply_settings(context: Context, *, live: bool) -> None:
    """Apply settings and shortcuts, and reload KWin if any changed."""
    before = len(context.report.changes)
    for section in read_sections(context.paths.machine / _SETTINGS):
        if context.wants(f"settings:{section.title}"):
            for line in section.lines:
                file, group, key, value = split_row(line, 4)
                ensure_setting(context, Setting(file, group, key, value))
    for shortcut in _shortcuts(context.paths):
        if context.wants(_shortcut_key(shortcut)):
            ensure_shortcut(context, shortcut)
    if live and not context.report.check and len(context.report.changes) > before:
        context.runner.run("qdbus-qt6", KWIN_SERVICE, "/KWin", "reconfigure")
        context.report.note(
            "log out and back in so every KDE setting takes effect (Fcitx5 and"
            " Super+Up need it)"
        )


def _shortcuts(paths: Paths) -> tuple[Shortcut, ...]:
    """Read the shortcuts of the repository."""
    return tuple(
        Shortcut(component, action, keys, description)
        for component, action, keys, description in read_table(
            paths.machine / _SHORTCUTS, 4
        )
    )


def _shortcut_key(shortcut: Shortcut) -> str:
    """Name a shortcut by its action."""
    return f"shortcut:{shortcut.component}:{shortcut.action}"
