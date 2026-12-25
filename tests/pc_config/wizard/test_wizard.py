"""Tests of the guided installation."""

from collections.abc import Collection, Iterable
from functools import partial

import pytest

from pc_config.shared.errors.model.exit_code import ExitCode
from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.selection import Selection
from pc_config.shared.setup.model.step import Step
from pc_config.shared.setup.utils.selection_file import read_selection, write_selection
from pc_config.wizard import wizard
from pc_config.wizard.model.scope import Scope


class Answers:
    """What the user answers, and what was asked."""

    def __init__(self) -> None:
        self.scope = Scope.EVERYTHING
        self.left_out: dict[str, frozenset[str]] = {}
        self.confirms = True
        self.scopes: list[Scope] = []
        self.previous: dict[str, Collection[str]] = {}
        self.confirmations: list[str] = []

    def ask_scope(self, scopes: Iterable[Scope]) -> Scope:
        """Return the scope."""
        self.scopes = list(scopes)
        return self.scope

    def ask_left_out(
        self, question: str, _: Iterable[Item], left_out: Collection[str]
    ) -> frozenset[str]:
        """Return what is left out for a question."""
        self.previous[question] = left_out
        return self.left_out.get(question, frozenset())

    def ask_confirmation(self, question: str) -> bool:
        """Return the confirmation."""
        self.confirmations.append(question)
        return self.confirms


@pytest.fixture
def answers(monkeypatch: pytest.MonkeyPatch) -> Answers:
    fake = Answers()
    monkeypatch.setattr(wizard, "ask_scope", fake.ask_scope)
    monkeypatch.setattr(wizard, "ask_left_out", fake.ask_left_out)
    monkeypatch.setattr(wizard, "ask_confirmation", fake.ask_confirmation)
    return fake


@pytest.fixture
def installed() -> list[str]:
    return []


@pytest.fixture
def steps(installed: list[str]) -> tuple[Step, ...]:
    def install(context: Context, *names: str) -> None:
        for name in names:
            if context.wants(name) and name not in installed:
                context.report.change(
                    f"install {name}", partial(installed.append, name)
                )

    return (
        Step(
            "apps",
            "Applications",
            lambda context: install(context, "anki", "act"),
            lambda _: (Item("anki", "Anki"), Item("act", "act")),
        ),
        Step("shell", "Shell", lambda context: install(context, "zsh")),
    )


def test_everything(
    context: Context, steps: tuple[Step, ...], answers: Answers, installed: list[str]
) -> None:
    assert wizard.run_wizard(context, steps) is ExitCode.OK
    assert installed == ["anki", "act", "zsh"]
    assert answers.scopes == [Scope.EVERYTHING, Scope.CUSTOM]
    assert answers.confirmations == ["Apply these changes (3)?"]


def test_custom_choices_are_applied_and_remembered(
    context: Context, steps: tuple[Step, ...], answers: Answers, installed: list[str]
) -> None:
    answers.scope = Scope.CUSTOM
    answers.left_out = {
        "Which parts?": frozenset({"shell"}),
        "Applications:": frozenset({"act"}),
    }
    wizard.run_wizard(context, steps)
    assert installed == ["anki"]
    selection = Selection(frozenset({"shell"}), {"apps": frozenset({"act"})})
    assert read_selection(context.paths) == selection


def test_same_as_last_time(
    context: Context, steps: tuple[Step, ...], answers: Answers, installed: list[str]
) -> None:
    write_selection(context.paths, Selection(items={"apps": frozenset({"anki"})}))
    answers.scope = Scope.PREVIOUS
    wizard.run_wizard(context, steps)
    assert answers.scopes[0] is Scope.PREVIOUS
    assert installed == ["act", "zsh"]


def test_custom_starts_from_the_last_choices(
    context: Context, steps: tuple[Step, ...], answers: Answers
) -> None:
    kept = {"apps": frozenset({"anki"})}
    write_selection(context.paths, Selection(items=kept))
    answers.scope = Scope.CUSTOM
    answers.left_out = {"Which parts?": frozenset({"apps"})}
    wizard.run_wizard(context, steps)
    # The items of a part that is left out are not asked, and not forgotten.
    assert list(answers.previous) == ["Which parts?"]
    assert read_selection(context.paths) == Selection(frozenset({"apps"}), kept)


def test_declining_changes_nothing(
    context: Context, steps: tuple[Step, ...], answers: Answers, installed: list[str]
) -> None:
    answers.confirms = False
    assert wizard.run_wizard(context, steps) is ExitCode.OK
    assert installed == []
    assert not (context.paths.config / "pc-config").exists()


def test_nothing_to_do(
    context: Context, steps: tuple[Step, ...], answers: Answers, installed: list[str]
) -> None:
    installed.extend(["anki", "act", "zsh"])
    assert wizard.run_wizard(context, steps) is ExitCode.OK
    assert answers.confirmations == []


def test_a_step_that_cannot_be_checked_is_still_offered(
    context: Context, answers: Answers
) -> None:
    def fail(_: Context) -> None:
        raise SetupError("flatpak is missing")

    steps = (Step("flatpak", "Flatpak", fail),)
    assert wizard.run_wizard(context, steps) is ExitCode.FAILED
    assert answers.confirmations == ["Apply these changes (0)?"]
