"""Shared fixtures: every test works inside a temporary folder."""

import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from pc_config.shared.logging.model.constant import APPLICATION_LOGGER
from pc_config.shared.report.model.report import Report
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.local_settings import LocalSettings
from pc_config.shared.setup.model.paths import Paths

from .fake_runner import FakeRunner


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Keep logs and settings away from the real home, and undo the log setup."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    logger = logging.getLogger(APPLICATION_LOGGER)
    level = logger.level
    yield
    logger.setLevel(level)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


@pytest.fixture
def paths(tmp_path: Path) -> Paths:
    """Return empty folders for the machine files, the home and the system."""
    for name in ("machine", "home", "root"):
        (tmp_path / name).mkdir()
    return Paths(
        tmp_path / "machine",
        tmp_path / "home",
        tmp_path / "backup",
        tmp_path / "root",
    )


@pytest.fixture
def runner() -> FakeRunner:
    """Return a runner that starts nothing."""
    return FakeRunner()


@pytest.fixture
def context(paths: Paths, runner: FakeRunner) -> Context:
    """Return a context that makes changes."""
    return Context(paths, runner, Report(check=False), LocalSettings())


@pytest.fixture
def checking(paths: Paths, runner: FakeRunner) -> Context:
    """Return a context that only looks."""
    return Context(paths, runner, Report(check=True), LocalSettings())
