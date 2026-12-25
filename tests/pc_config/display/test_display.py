"""Tests of the monitors."""

import json
from dataclasses import replace

import pytest

from pc_config.display.display import apply_display, display_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write

_MODES = [{"id": "1", "name": "1920x1080@60"}, {"id": "2", "name": "1920x1080@165"}]


def _state(first_mode: str) -> str:
    first = {
        "name": "DP-2",
        "connected": True,
        "currentModeId": first_mode,
        "modes": _MODES,
        "pos": {"x": 0, "y": 0},
        "priority": 1,
    }
    return json.dumps({"outputs": [first, {"name": "DP-3", "connected": False}]})


@pytest.fixture(autouse=True)
def monitors(paths: Paths) -> None:
    text = "DP-2 | 1920x1080@165 | 0,0 | 1\nDP-3 | 1920x1080@60 | 1920,0 | 2\n"
    write(paths.machine / "config/display.conf", text)


def test_without_session(context: Context, runner: FakeRunner) -> None:
    apply_display(context)
    assert runner.commands == []


@pytest.mark.parametrize("mode", ["1", ""])
def test_wrong_mode_is_set(context: Context, runner: FakeRunner, mode: str) -> None:
    runner.answers = {"busctl": "", "kscreen-doctor -j": _state(mode)}
    apply_display(context)
    assert runner.commands == [
        "kscreen-doctor output.DP-2.enable output.DP-2.mode.1920x1080@165 "
        + "output.DP-2.position.0,0 output.DP-2.priority.1"
    ]


def test_right_mode_is_left_alone(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"busctl": "", "kscreen-doctor -j": _state("2")}
    apply_display(context)
    assert runner.commands == []


def test_left_out_monitor(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"busctl": "", "kscreen-doctor -j": _state("1")}
    item = Item("DP-2", "DP-2: 1920x1080@165 at 0,0")
    assert display_items(context.paths)[0] == item
    apply_display(replace(context, left_out=frozenset({"DP-2"})))
    assert runner.commands == []
