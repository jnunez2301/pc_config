"""Theme and wallpaper."""

from pathlib import Path

from ...shared.files.utils.managed_file import ensure_file, files_in
from ...shared.setup.model.context import Context
from ...shared.setup.model.paths import Paths
from ..model.constant import THEME
from ..model.setting import Setting
from .settings import read_setting

_DESKTOP_FILE = "plasma-org.kde.plasma.desktop-appletsrc"


def wallpapers(paths: Paths) -> list[Path]:
    """Return the private wallpapers. The first one is used."""
    return files_in(paths.local / "wallpaper")


def ensure_theme(context: Context, *, live: bool) -> None:
    """Apply the global theme, which needs a running session."""
    setting = Setting("kdeglobals", "KDE", "LookAndFeelPackage", THEME)
    if read_setting(context, setting) == THEME:
        context.report.ok(f"theme {THEME}")
    elif live:
        context.report.change(
            f"apply theme {THEME}",
            lambda: context.runner.run("plasma-apply-lookandfeel", "-a", THEME),
        )


def ensure_wallpaper(context: Context, *, live: bool) -> None:
    """Copy the wallpaper and use it, which needs a running session."""
    images = wallpapers(context.paths)
    if not images:
        context.report.skip("wallpaper (nothing in machine/local/wallpaper)")
        return
    pictures = Path(context.runner.output("xdg-user-dir", "PICTURES"))
    target = pictures / images[0].name
    ensure_file(context, images[0], target)
    desktop = context.paths.config / _DESKTOP_FILE
    used = desktop.read_text(encoding="utf-8") if desktop.is_file() else ""
    if f"Image=file://{target}\n" in used:
        context.report.ok("wallpaper")
    elif live:
        context.report.change(
            "set wallpaper",
            lambda: context.runner.run("plasma-apply-wallpaperimage", str(target)),
        )
