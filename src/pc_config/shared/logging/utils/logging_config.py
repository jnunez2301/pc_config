"""Logging setup."""

import logging
from pathlib import Path

from ...files.model.constant import OWNER_ONLY
from ..model.constant import (
    APPLICATION_LOGGER,
    CONSOLE_FORMAT,
    DATE_FORMAT,
    FILE_FORMAT,
    KEPT_LOGS,
    REPORT_LOGGER,
)


def configure_logging(log_file: Path, *, verbose: bool) -> None:
    """Log everything to a file, and to standard error when verbose."""
    log_file.parent.mkdir(parents=True, exist_ok=True)
    # Commands can include private host names and addresses.
    log_file.touch(OWNER_ONLY)
    _remove_old_logs(log_file.parent)
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(FILE_FORMAT, DATE_FORMAT))
    handlers: list[logging.Handler] = [file_handler]
    if verbose:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(CONSOLE_FORMAT))
        console_handler.addFilter(lambda record: record.name != REPORT_LOGGER)
        handlers.append(console_handler)

    logger = logging.getLogger(APPLICATION_LOGGER)
    logger.setLevel(logging.DEBUG)
    for previous in list(logger.handlers):
        logger.removeHandler(previous)
        previous.close()
    for handler in handlers:
        logger.addHandler(handler)


def _remove_old_logs(folder: Path) -> None:
    """Keep the newest logs. Their names start with the date."""
    for old in sorted(folder.glob("*.log"))[:-KEPT_LOGS]:
        old.unlink()
