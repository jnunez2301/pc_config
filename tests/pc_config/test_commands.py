"""Tests of the commands."""

import sys
from typing import cast

import pytest

from pc_config import commands
from pc_config.arguments.model.arguments import Arguments
from pc_config.arguments.model.command import Command
from pc_config.commands import run_command
from pc_config.shared.errors.model.exit_code import ExitCode
from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.paths import Paths
from pc_config.shared.setup.model.selection import Selection
from pc_config.shared.setup.model.step import Step
from pc_config.shared.setup.utils.selection_file import write_selection
from tests.fake_runner import FakeRunner
from tests.files import write


@pytest.fixture
def ran() -> list[str]:
    return []


@pytest.fixture(autouse=True)
def steps(monkeypatch: pytest.MonkeyPatch, ran: list[str]) -> tuple[Step, ...]:
    def step(name: str) -> Step:
        return Step(name, "", lambda c: c.report.change(name, lambda: ran.append(name)))

    fake = (step("one"), step("two"))
    monkeypatch.setattr(commands, "STEPS", fake)
    return fake


def test_status_only_looks(paths: Paths, runner: FakeRunner, ran: list[str]) -> None:
    code = run_command(Arguments(Command.STATUS), paths, runner)
    assert code is ExitCode.PENDING
    assert ran == []


def test_apply_respects_the_saved_choices(
    paths: Paths, runner: FakeRunner, ran: list[str]
) -> None:
    write_selection(paths, Selection(frozenset({"one"})))
    assert run_command(Arguments(Command.APPLY), paths, runner) is ExitCode.OK
    assert ran == ["two"]


def test_a_named_step_runs_even_if_it_was_left_out(
    paths: Paths, runner: FakeRunner, ran: list[str], steps: tuple[Step, ...]
) -> None:
    write_selection(paths, Selection(frozenset({"one"})))
    run_command(Arguments(Command.APPLY, steps[:1]), paths, runner)
    assert ran == ["one"]


def test_capture(paths: Paths, runner: FakeRunner) -> None:
    source = write(paths.machine / "home/.zshrc", "old")
    write(paths.home / ".zshrc", "new")
    assert run_command(Arguments(Command.CAPTURE), paths, runner) is ExitCode.OK
    assert source.read_text() == "new"


def test_list(
    paths: Paths, runner: FakeRunner, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_command(Arguments(Command.LIST), paths, runner) is ExitCode.OK
    assert [line.strip() for line in capsys.readouterr().out.splitlines()] == [
        "one",
        "two",
    ]


def test_a_command_without_code_is_a_bug(paths: Paths, runner: FakeRunner) -> None:
    unknown = Arguments(cast(Command, "unknown"))
    with pytest.raises(AssertionError):
        run_command(unknown, paths, runner)


def test_setup_needs_a_terminal(
    paths: Paths, runner: FakeRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False, raising=False)
    with pytest.raises(SetupError, match="needs a terminal"):
        run_command(Arguments(Command.SETUP), paths, runner)


def test_setup_starts_the_guide(
    paths: Paths,
    runner: FakeRunner,
    monkeypatch: pytest.MonkeyPatch,
    steps: tuple[Step, ...],
) -> None:
    def guide(_: Context, offered: tuple[Step, ...]) -> ExitCode:
        assert offered == steps
        return ExitCode.OK

    monkeypatch.setattr(sys.stdin, "isatty", lambda: True, raising=False)
    monkeypatch.setattr(commands, "run_wizard", guide)
    assert run_command(Arguments(Command.SETUP), paths, runner) is ExitCode.OK
