"""Tests of the steps with the real files of the repository."""

import tarfile
from pathlib import Path

import pytest

from pc_config.kde.model.constant import NO_KEYS
from pc_config.kde.utils.key_codes import key_code
from pc_config.shared.files.utils.table import read_table
from pc_config.shared.setup.model.paths import Paths
from pc_config.shared.setup.model.step import Step
from pc_config.shell.model.constant import CLONES
from pc_config.shell.shell import fallback_archive
from pc_config.steps import STEPS

_MACHINE = Path(__file__).parents[2] / "machine"


def test_names_are_unique() -> None:
    names = [step.name for step in STEPS]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("step", STEPS, ids=lambda step: step.name)
def test_items_are_unique_and_named(step: Step, tmp_path: Path) -> None:
    items = step.items(Paths(_MACHINE, tmp_path, tmp_path))
    keys = [item.key for item in items]
    assert len(keys) == len(set(keys))
    assert all(item.label and not item.key.endswith(":") for item in items)


def test_shortcuts_use_known_keys() -> None:
    rows = read_table(_MACHINE / "config/kde/shortcuts.conf", 4)
    assert all(keys == NO_KEYS or key_code(keys) for _, _, keys, _ in rows)


@pytest.mark.parametrize("url", [url for url, _ in CLONES])
def test_every_clone_has_a_copy_with_its_license(url: str, tmp_path: Path) -> None:
    archive = fallback_archive(Paths(_MACHINE, tmp_path, tmp_path), url)
    with tarfile.open(archive) as copy:
        assert any(name.startswith(("LICENSE", "COPYING")) for name in copy.getnames())
