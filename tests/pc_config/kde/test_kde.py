"""Tests of the KDE step."""

from dataclasses import replace

import pytest

from pc_config.kde.kde import apply_kde, kde_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write

_RELOAD = "qdbus-qt6 org.kde.KWin /KWin reconfigure"


@pytest.fixture(autouse=True)
def lists(paths: Paths, runner: FakeRunner) -> None:
    folder = paths.machine / "config/kde"
    write(
        folder / "settings.conf", "# Never lock\nlockrc | Daemon | Autolock | false\n"
    )
    write(folder / "shortcuts.conf", "kwin | Tile | none | Tile\n")
    runner.programs = {"kwriteconfig6"}
    runner.answers = {"kreadconfig6": "wrong", "xdg-user-dir": str(paths.home)}


def test_without_kde(context: Context, runner: FakeRunner) -> None:
    runner.programs = set()
    apply_kde(context)
    assert context.report.changes == []
    assert context.report.notes == [
        "KDE Plasma is not installed: skipping its settings"
    ]


def test_before_the_first_login(context: Context, runner: FakeRunner) -> None:
    apply_kde(context)
    assert len(runner.commands) == 2
    assert _RELOAD not in runner.commands
    (note,) = context.report.notes
    assert "not inside a Plasma session" in note


def test_in_a_session_kwin_reloads(context: Context, runner: FakeRunner) -> None:
    runner.answers["busctl"] = ""
    apply_kde(context)
    assert runner.commands[-1] == _RELOAD
    (note,) = context.report.notes
    assert "log out" in note


def test_checking_does_not_reload(checking: Context, runner: FakeRunner) -> None:
    runner.answers["busctl"] = ""
    apply_kde(checking)
    assert len(checking.report.changes) == 3
    assert runner.commands == []


def test_everything_can_be_left_out(context: Context, runner: FakeRunner) -> None:
    runner.answers["busctl"] = ""
    without = {item.key for item in kde_items(context.paths)}
    write(context.paths.local / "wallpaper/lake.jpg")
    keys = {item.key for item in kde_items(context.paths)}
    assert keys == {
        "theme",
        "wallpaper",
        "settings:Never lock",
        "shortcut:kwin:Tile",
    }
    assert keys - without == {"wallpaper"}
    apply_kde(replace(context, left_out=frozenset(keys)))
    assert runner.commands == []
