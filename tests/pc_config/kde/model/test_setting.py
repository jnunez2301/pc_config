"""Tests of where settings are stored."""

import pytest

from pc_config.kde.model.setting import Setting
from pc_config.kde.model.shortcut import Shortcut


@pytest.mark.parametrize(
    ("group", "options"),
    [
        ("Layout", ("--group", "Layout")),
        ("Desktop Entry", ("--group", "Desktop Entry")),
        ("[AC][Display]", ("--group", "AC", "--group", "Display")),
    ],
)
def test_groups(group: str, options: tuple[str, ...]) -> None:
    location = Setting("file", group, "key", "value").location
    assert location == ("--file", "file", *options, "--key", "key")


def test_shortcuts_of_applications_have_their_own_group() -> None:
    application = Shortcut("editor.desktop", "_launch", "Meta+R", "Editor")
    component = Shortcut("kwin", "Tile", "none", "Tile")
    assert application.stored_as("x").location[2:6] == (
        "--group",
        "services",
        "--group",
        "editor.desktop",
    )
    assert component.stored_as("x").location[2:4] == ("--group", "kwin")
