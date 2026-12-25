"""Tests of the folders."""

from pathlib import Path

from pc_config.shared.setup.model.paths import Paths


def test_paths_in_the_home_folder_are_shortened() -> None:
    paths = Paths(Path("/machine"), Path("/home/me"), Path("/backup"))
    assert paths.shown(Path("/home/me/.zshrc")) == "~/.zshrc"
    assert paths.shown(Path("/etc/hosts")) == "/etc/hosts"
    assert paths.local == Path("/machine/local")
    assert paths.config == Path("/home/me/.config")
