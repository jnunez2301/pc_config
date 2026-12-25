"""Tests with real, harmless programs."""

import logging
from pathlib import Path

import pytest

from pc_config.shared.command.model.command_error import CommandError
from pc_config.shared.command.model.command_runner import CommandRunner


def test_run_uses_folder_and_environment(tmp_path: Path) -> None:
    CommandRunner().run(
        "sh", "-c", 'echo "$COLOR" > result', cwd=tmp_path, env={"COLOR": "red"}
    )
    assert (tmp_path / "result").read_text() == "red\n"


def test_run_passes_text_and_hides_its_echo(
    tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    CommandRunner().run("tee", str(tmp_path / "copy"), stdin="secret\n")
    assert (tmp_path / "copy").read_text() == "secret\n"
    assert capfd.readouterr().out == ""


@pytest.mark.parametrize("command", ["false", "program-that-does-not-exist"])
def test_failures_are_expected_errors(command: str) -> None:
    with pytest.raises(CommandError, match=command):
        CommandRunner().run(command)
    with pytest.raises(CommandError, match=command):
        CommandRunner().output(command)


def test_output_is_in_english_and_keeps_the_error_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("LC_ALL", "es_ES.UTF-8")
    runner = CommandRunner()
    assert runner.output("sh", "-c", 'echo "$LC_ALL"') == "C.UTF-8"
    with pytest.raises(CommandError, match="the reason"):
        runner.output("sh", "-c", "echo the reason >&2; exit 1")


def test_questions_about_programs() -> None:
    runner = CommandRunner()
    assert runner.succeeds("true")
    assert not runner.succeeds("false")
    assert runner.output_or_empty("echo", "text") == "text"
    assert runner.output_or_empty("false") == ""
    assert runner.exists("sh")
    assert not runner.exists("program-that-does-not-exist")


def test_commands_are_logged_without_their_private_input(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    runner = CommandRunner()
    runner.run("tee", stdin="secret text", env={"TOKEN": "secret value"})
    runner.output("echo", "two words")
    runner.succeeds("sh", "-c", "echo the reason >&2; exit 3")
    runner.succeeds("program-that-does-not-exist")
    with pytest.raises(CommandError):
        runner.run("false")
    levels = [record.levelname for record in caplog.records]
    assert levels == ["INFO", "INFO", "DEBUG", "DEBUG", "DEBUG", "INFO", "WARNING"]
    assert "Running: tee" in caplog.text
    assert "echo 'two words'" in caplog.text
    assert "exit code 3" in caplog.text
    assert "the reason" in caplog.text
    assert "secret" not in caplog.text


def test_long_commands_are_shortened(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    CommandRunner().output("echo", "word\n" * 1000)
    (message,) = caplog.messages
    assert len(message) < 1100
    assert message.endswith("[...]")
