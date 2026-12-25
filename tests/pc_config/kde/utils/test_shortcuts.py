"""Tests of the shortcuts."""

from pc_config.kde.model.shortcut import Shortcut
from pc_config.kde.utils.shortcuts import ensure_shortcut
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner

_EDITOR = Shortcut("editor.desktop", "_launch", "Meta+R", "Editor")
_TILE = Shortcut("kwin", "Tile Top", "none", "Tile")
_CALL = (
    "busctl --user --quiet call org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel"
)


def test_right_keys_are_left_alone(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"kreadconfig6": "Meta+R"}
    ensure_shortcut(context, _EDITOR)
    assert runner.commands == []


def test_outside_a_session_only_the_file_changes(
    context: Context, runner: FakeRunner
) -> None:
    runner.answers = {"kreadconfig6": ""}
    ensure_shortcut(context, _TILE)
    (command,) = runner.commands
    assert command.endswith("--group kwin --key Tile Top -- none,none,Tile")


def test_application_in_a_session(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"kreadconfig6": "", "busctl": ""}
    ensure_shortcut(context, _EDITOR)
    write, register, set_keys = runner.commands
    assert write.endswith("--key _launch -- Meta+R")
    owner = "4 editor.desktop _launch Editor Editor"
    assert register == f"{_CALL} doRegister as {owner}"
    assert set_keys == (
        f"{_CALL} setShortcutKeys asa(ai)u {owner} 1 4 268435538 0 0 0 6"
    )


def test_component_in_a_session(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"kreadconfig6": "Meta+Up,Meta+Up,Tile up", "busctl": ""}
    ensure_shortcut(context, _TILE)
    write, set_keys = runner.commands
    assert write.endswith("-- none,Meta+Up,Tile up")
    assert set_keys == (f"{_CALL} setForeignShortcutKeys asa(ai) 4 kwin Tile Top   0")
