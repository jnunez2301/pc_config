"""Tests of the files of the home folder."""

from dataclasses import replace

import pytest

from pc_config.dotfiles.dotfiles import apply_dotfiles, dotfile_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.paths import Paths
from tests.files import write


@pytest.fixture(autouse=True)
def files(paths: Paths) -> None:
    write(paths.machine / "home/.zshrc.tmpl", "cd @HOME@")
    write(paths.machine / "home-seed/.config/obs.ini", "first")
    write(paths.machine / "config/autostart.txt", "steam\nmissing\n")
    write(paths.root / "usr/share/applications/steam.desktop", "[Desktop Entry]")
    write(
        paths.local / "home/.ssh/config",
        "Host server\n  IdentityFile ~/.ssh/server\n  IdentityFile ~/.ssh/other\n",
    )
    write(paths.home / ".ssh/other")


def test_new_machine(context: Context) -> None:
    apply_dotfiles(context)
    home = context.paths.home
    assert (home / ".zshrc").read_text() == f"cd {home}"
    assert (home / ".config/obs.ini").read_text() == "first"
    assert (home / ".config/autostart/steam.desktop").is_file()
    assert not (home / ".config/autostart/missing.desktop").exists()
    (note,) = context.report.notes
    assert note.startswith("SSH key ~/.ssh/server is missing")


def test_files_that_applications_rewrite_are_kept(context: Context) -> None:
    target = write(context.paths.home / ".config/obs.ini", "changed by OBS")
    apply_dotfiles(context)
    assert target.read_text() == "changed by OBS"


def test_without_private_files(context: Context) -> None:
    empty = replace(context.paths, machine=context.paths.root / "empty")
    write(empty.machine / "config/autostart.txt")
    apply_dotfiles(replace(context, paths=empty))
    (note,) = context.report.notes
    assert note.startswith("no machine/local/ folder")


def test_everything_can_be_left_out(context: Context) -> None:
    items = dotfile_items(context.paths)
    assert items[0] == Item(".zshrc", "~/.zshrc", "Files")
    keys = frozenset(item.key for item in items)
    assert keys == {
        ".zshrc",
        ".ssh/config",
        ".config/obs.ini",
        "autostart:steam",
        "autostart:missing",
    }
    apply_dotfiles(replace(context, left_out=keys))
    assert context.report.changes == []
