"""Tests of the lists and tables."""

from pathlib import Path

import pytest

from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.files.model.section import Section
from pc_config.shared.files.utils.table import read_list, read_sections, read_table
from tests.files import write

_TEXT = """# What this file is

# Browsers
chrome   # the default
https://example.com/#anchor

untitled
"""


def test_sections_take_their_title_from_the_comment(tmp_path: Path) -> None:
    assert read_sections(write(tmp_path / "list", _TEXT)) == (
        Section("Browsers", ("chrome", "https://example.com/#anchor")),
        Section("", ("untitled",)),
    )


def test_list_joins_the_sections(tmp_path: Path) -> None:
    lines = read_list(write(tmp_path / "list", _TEXT))
    assert lines == ("chrome", "https://example.com/#anchor", "untitled")


def test_table_splits_rows(tmp_path: Path) -> None:
    path = write(tmp_path / "table", "a | b c\nd |\n")
    assert read_table(path, 2) == (("a", "b c"), ("d", ""))
    with pytest.raises(SetupError, match="expected 3 columns in: a"):
        read_table(path, 3)
