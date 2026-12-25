"""Tests of the panels."""

import pytest

from pc_config.panels.panels import apply_panels
from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write

_CALL = "qdbus-qt6 org.kde.plasmashell /PlasmaShell"
_SCRIPT = f"{_CALL} org.kde.PlasmaShell.evaluateScript var MODE="


@pytest.fixture(autouse=True)
def script(paths: Paths) -> None:
    write(paths.machine / "config/kde/panels.js", "// panels")


def test_without_session(context: Context) -> None:
    apply_panels(context)
    assert context.report.changes == []


def test_right_panels_are_left_alone(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"busctl": "", f"{_SCRIPT}'check'; // panels": "same"}
    apply_panels(context)
    assert context.report.changes == []


def test_different_panels_are_rebuilt(context: Context, runner: FakeRunner) -> None:
    layout = write(
        context.paths.config / "plasma-org.kde.plasma.desktop-appletsrc", "old"
    )
    runner.answers = {
        "busctl": "",
        f"{_SCRIPT}'check'": "different: 2 panels on screen 0",
        f"{_SCRIPT}'build'": "",
    }
    apply_panels(context)
    assert context.report.changes == ["rebuild panels (2 panels on screen 0)"]
    assert (context.paths.backup / layout.relative_to("/")).read_text() == "old"


def test_script_error(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"busctl": "", _SCRIPT: "Error: line 3"}
    with pytest.raises(SetupError, match="Error: line 3"):
        apply_panels(context)
