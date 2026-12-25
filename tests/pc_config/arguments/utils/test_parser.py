"""Tests of the command line."""

import pytest

from pc_config.arguments.model.command import Command
from pc_config.arguments.utils.parser import parse_arguments


def test_without_arguments_the_guided_setup_starts() -> None:
    arguments = parse_arguments([])
    assert arguments.command is Command.SETUP
    assert arguments.steps == ()


def test_steps_run_in_their_own_order() -> None:
    arguments = parse_arguments(["apply", "kde", "system"])
    assert arguments.command is Command.APPLY
    assert [step.name for step in arguments.steps] == ["system", "kde"]


@pytest.mark.parametrize("command", list(Command))
def test_every_command_is_accepted(command: Command) -> None:
    assert parse_arguments([command]).command is command


def test_unknown_step_is_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as error:
        parse_arguments(["status", "kdee"])
    assert error.value.code == 2
    assert "unknown step 'kdee'" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("argv", "verbose"),
    [
        (["-v"], True),
        (["-v", "status"], True),
        (["status", "kde", "--verbose"], True),
        (["status"], False),
    ],
)
def test_verbose_goes_before_or_after_the_command(
    argv: list[str], verbose: bool
) -> None:
    assert parse_arguments(argv).verbose is verbose
