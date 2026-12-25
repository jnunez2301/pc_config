"""Tests of the questions, typing on a simulated terminal."""

from collections.abc import Iterator

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import PipeInput, create_pipe_input
from prompt_toolkit.output import DummyOutput

from pc_config.shared.setup.model.item import Item
from pc_config.wizard.model.scope import Scope
from pc_config.wizard.utils.questions import (
    ask_confirmation,
    ask_left_out,
    ask_scope,
)

_DOWN = "\x1b[B"
_ENTER = "\r"
_ITEMS = (
    Item("chrome", "Chrome", "Browsers"),
    Item("brave", "Brave", "Browsers"),
    Item("git", "Git", "Development"),
)


@pytest.fixture
def keyboard() -> Iterator[PipeInput]:
    with (
        create_pipe_input() as keys,
        create_app_session(input=keys, output=DummyOutput()),
    ):
        yield keys


def test_scope(keyboard: PipeInput) -> None:
    keyboard.send_text(_DOWN + _ENTER)
    assert ask_scope([Scope.EVERYTHING, Scope.CUSTOM]) is Scope.CUSTOM


def test_enter_keeps_the_previous_choice(keyboard: PipeInput) -> None:
    keyboard.send_text(_ENTER)
    assert ask_left_out("Which?", _ITEMS, {"brave", "gone"}) == {"brave"}


def test_space_toggles_an_item(keyboard: PipeInput) -> None:
    keyboard.send_text(f" {_DOWN} {_DOWN} {_ENTER}")
    assert ask_left_out("Which?", _ITEMS, {"brave"}) == {"chrome", "git"}


def test_items_without_group(keyboard: PipeInput) -> None:
    keyboard.send_text(f" {_ENTER}")
    assert ask_left_out("Which?", [Item("a", "A")], ()) == {"a"}


@pytest.mark.parametrize(("keys", "answer"), [("y", True), (_ENTER, False)])
def test_confirmation(keyboard: PipeInput, keys: str, answer: bool) -> None:
    keyboard.send_text(keys)
    assert ask_confirmation("Apply?") is answer


def test_ctrl_c_leaves(keyboard: PipeInput) -> None:
    keyboard.send_text("\x03")
    with pytest.raises(KeyboardInterrupt):
        ask_confirmation("Apply?")
