"""Tests of the logging setup."""

import logging
from pathlib import Path

import pytest

from pc_config.shared.logging.model.constant import KEPT_LOGS, REPORT_LOGGER
from pc_config.shared.logging.utils.logging_config import configure_logging
from tests.files import write

_LOGGER = "pc_config.anything"


def test_everything_goes_to_a_private_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = tmp_path / "log/run.log"
    configure_logging(log_file, verbose=False)
    logging.getLogger(_LOGGER).debug("value: %s", 1)
    assert log_file.read_text().endswith("[DEBUG] value: 1\n")
    assert log_file.stat().st_mode & 0o777 == 0o600
    assert capsys.readouterr().err == ""


def test_verbose_does_not_repeat_the_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = tmp_path / "run.log"
    configure_logging(log_file, verbose=True)
    logging.getLogger(_LOGGER).info("a command")
    logging.getLogger(REPORT_LOGGER).info("a finding")
    assert capsys.readouterr().err == "[INFO] a command\n"
    assert "a finding" in log_file.read_text()


def test_a_second_setup_replaces_the_first(tmp_path: Path) -> None:
    configure_logging(tmp_path / "1.log", verbose=True)
    configure_logging(tmp_path / "2.log", verbose=False)
    logging.getLogger(_LOGGER).info("once")
    assert (tmp_path / "1.log").read_text() == ""
    assert (tmp_path / "2.log").read_text().count("once") == 1


def test_old_logs_are_removed(tmp_path: Path) -> None:
    for number in range(KEPT_LOGS + 5):
        write(tmp_path / f"20260101-{number:06}.log")
    configure_logging(tmp_path / "20260102-000000.log", verbose=False)
    names = sorted(path.name for path in tmp_path.glob("*.log"))
    assert len(names) == KEPT_LOGS
    assert names[0] == "20260101-000006.log"
    assert names[-1] == "20260102-000000.log"
