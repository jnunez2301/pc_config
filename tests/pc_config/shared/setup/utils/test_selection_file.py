"""Tests of the remembered choices."""

import pytest

from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.paths import Paths
from pc_config.shared.setup.model.selection import Selection
from pc_config.shared.setup.utils.selection_file import read_selection, write_selection
from tests.files import write


def test_nothing_is_left_out_by_default(paths: Paths) -> None:
    assert read_selection(paths) == Selection()


def test_choices_are_remembered(paths: Paths) -> None:
    selection = Selection(frozenset({"tablet"}), {"apps": frozenset({"anki", "act"})})
    write_selection(paths, selection)
    assert read_selection(paths) == selection
    assert read_selection(paths).left_out("packages") == frozenset()


def test_steps_without_exclusions_are_not_saved(paths: Paths) -> None:
    write_selection(paths, Selection(items={"apps": frozenset()}))
    assert read_selection(paths) == Selection()


@pytest.mark.parametrize("text", ["{", "{}", "[]", '{"steps": [], "items": []}'])
def test_damaged_file_is_reported(paths: Paths, text: str) -> None:
    write(paths.config / "pc-config/selection.json", text)
    with pytest.raises(SetupError, match="damaged"):
        read_selection(paths)
