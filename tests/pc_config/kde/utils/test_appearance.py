"""Tests of the theme and the wallpaper."""

from pc_config.kde.utils.appearance import ensure_theme, ensure_wallpaper
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner
from tests.files import write

_THEME = "org.fedoraproject.fedoradark.desktop"


def test_theme(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"kreadconfig6": "light"}
    ensure_theme(context, live=False)
    assert runner.commands == []
    ensure_theme(context, live=True)
    assert runner.commands == [f"plasma-apply-lookandfeel -a {_THEME}"]
    runner.answers = {"kreadconfig6": _THEME}
    ensure_theme(context, live=True)
    assert len(runner.commands) == 1


def test_without_wallpaper(context: Context) -> None:
    ensure_wallpaper(context, live=True)
    assert context.report.changes == []


def test_wallpaper(context: Context, runner: FakeRunner) -> None:
    pictures = context.paths.home / "Pictures"
    runner.answers = {"xdg-user-dir": str(pictures)}
    write(context.paths.local / "wallpaper/lake.jpg", "image")
    ensure_wallpaper(context, live=False)
    assert (pictures / "lake.jpg").read_text() == "image"
    assert runner.commands == []
    ensure_wallpaper(context, live=True)
    assert runner.commands == [f"plasma-apply-wallpaperimage {pictures}/lake.jpg"]
    write(
        context.paths.config / "plasma-org.kde.plasma.desktop-appletsrc",
        f"Image=file://{pictures}/lake.jpg\n",
    )
    ensure_wallpaper(context, live=True)
    assert len(runner.commands) == 1
