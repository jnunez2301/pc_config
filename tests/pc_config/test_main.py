"""Tests of the entry point."""

import os
import runpy
from pathlib import Path

import pytest

from pc_config import main as entry
from pc_config.arguments.model.arguments import Arguments
from pc_config.shared.command.model.command_runner import CommandRunner
from pc_config.shared.errors.model.exit_code import ExitCode
from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.paths import Paths
from tests.files import write


def _log() -> Path:
    """Return the only log."""
    (path,) = (Path.home() / ".local/state/pc-config/log").iterdir()
    return path


@pytest.fixture(autouse=True)
def user(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(os, "geteuid", lambda: 1000)


def test_paths(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[Paths] = []

    def run(_: Arguments, paths: Paths, __: CommandRunner) -> ExitCode:
        seen.append(paths)
        return ExitCode.PENDING

    monkeypatch.setattr(entry, "run_command", run)
    assert entry.main(["status"]) == 3
    assert (seen[0].machine / "packages/dnf.txt").is_file()
    assert seen[0].backup.is_relative_to(Path.home() / ".local/state/pc-config/backup")


@pytest.mark.parametrize(
    ("error", "code", "message"),
    [
        (SetupError("bad file"), 1, "Error: bad file"),
        (PermissionError("denied"), 1, "Error: denied"),
        (KeyboardInterrupt(), 130, "Interrupted"),
    ],
)
def test_expected_failures(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    error: BaseException,
    code: int,
    message: str,
) -> None:
    def run(_: Arguments, __: Paths, ___: CommandRunner) -> ExitCode:
        raise error

    monkeypatch.setattr(entry, "run_command", run)
    assert entry.main(["status"]) == code
    err = capsys.readouterr().err
    assert message in err
    # Only a failure needs the log.
    assert (f"Details: {_log()}" in err) is (code == 1)


def test_the_log_tells_the_whole_run() -> None:
    entry.main(["list"])
    text = _log().read_text()
    assert "[INFO] Command: list" in text
    assert "[INFO] Exit code: 0" in text


def test_a_bug_is_logged_and_shown(monkeypatch: pytest.MonkeyPatch) -> None:
    def run(_: Arguments, __: Paths, ___: CommandRunner) -> ExitCode:
        raise ValueError("a bug")

    monkeypatch.setattr(entry, "run_command", run)
    with pytest.raises(ValueError, match="a bug"):
        entry.main(["status"])
    text = _log().read_text()
    assert "[ERROR] Unexpected error\nTraceback" in text


def test_without_place_for_the_log(capsys: pytest.CaptureFixture[str]) -> None:
    write(Path.home() / ".local/state/pc-config", "not a folder")
    assert entry.main(["list"]) == 1
    err = capsys.readouterr().err
    assert "Error: " in err
    assert "Details" not in err


def test_root_is_refused(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    assert entry.main(["apply"]) == 2
    assert "Run this as your user" in capsys.readouterr().err


def test_module(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["pc_config", "list"])
    with pytest.raises(SystemExit) as error:
        runpy.run_module("pc_config", run_name="__main__")
    assert error.value.code == 0
