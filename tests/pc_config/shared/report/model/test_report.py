"""Tests of the report."""

import pytest

from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.report.model.report import Report


def _fail() -> None:
    raise SetupError("no network")


def test_checking_never_runs_the_action(capsys: pytest.CaptureFixture[str]) -> None:
    report = Report(check=True)
    report.change("delete everything", _fail)
    assert report.changes == ["delete everything"]
    assert "would" in capsys.readouterr().out


def test_applying_runs_the_action() -> None:
    done: list[str] = []
    Report(check=False).change("work", lambda: done.append("work"))
    assert done == ["work"]


def test_a_failure_stops_the_step_unless_optional() -> None:
    report = Report(check=False)
    with pytest.raises(SetupError):
        report.change("install", _fail)
    report.change("install extra", _fail, optional=True)
    assert report.notes == ["failed: install extra: no network"]


def test_brief_shows_only_sections_with_changes(
    capsys: pytest.CaptureFixture[str],
) -> None:
    report = Report(check=True, brief=True)
    report.title("quiet")
    report.ok("fine")
    report.skip("not here")
    report.title("busy")
    report.change("one", _fail)
    report.change("two", _fail)
    out = capsys.readouterr().out
    assert out.count("busy") == 1
    assert not any(text in out for text in ("quiet", "fine", "not here"))


def test_full_report_shows_everything(capsys: pytest.CaptureFixture[str]) -> None:
    report = Report(check=True)
    report.title("quiet")
    report.ok("fine")
    report.skip("not here")
    out = capsys.readouterr().out
    assert all(text in out for text in ("quiet", "fine", "not here"))
