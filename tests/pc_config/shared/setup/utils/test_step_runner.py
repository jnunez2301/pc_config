"""Tests of running steps."""

import pytest

from pc_config.shared.errors.model.exit_code import ExitCode
from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.selection import Selection
from pc_config.shared.setup.model.step import Step
from pc_config.shared.setup.utils.step_runner import run_steps, summarize


def _fail(_: Context) -> None:
    raise SetupError("no network")


def _change(context: Context) -> None:
    for key in ("one", "two"):
        if context.wants(key):
            context.report.change(key, lambda: None)


def test_a_failed_step_does_not_stop_the_others(
    context: Context,
    capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    steps = (Step("bad", "", _fail), Step("good", "", _change))
    selection = Selection(items={"good": frozenset({"two"})})
    assert run_steps(context, steps, selection) == ("bad",)
    assert context.report.changes == ["one"]
    assert "failed: no network" in capsys.readouterr().out
    assert "Step bad failed" in caplog.text


def test_summary_after_applying(
    context: Context, capsys: pytest.CaptureFixture[str]
) -> None:
    assert summarize(context, ()) is ExitCode.OK
    assert "0 changes made." in capsys.readouterr().out
    context.paths.backup.mkdir()
    context.report.note("reboot")
    assert summarize(context, ("kde",)) is ExitCode.FAILED
    out = capsys.readouterr().out
    assert "- reboot" in out
    assert str(context.paths.backup) in out
    assert "./pc apply kde" in out


def test_summary_after_checking(
    checking: Context, capsys: pytest.CaptureFixture[str]
) -> None:
    assert summarize(checking, ()) is ExitCode.OK
    checking.report.change("one", lambda: None)
    assert summarize(checking, ()) is ExitCode.PENDING
    assert "1 change pending." in capsys.readouterr().out
