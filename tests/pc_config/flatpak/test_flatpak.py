"""Tests of the Flathub applications."""

from dataclasses import replace

import pytest

from pc_config.flatpak.flatpak import apply_flatpak, flatpak_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write


@pytest.fixture(autouse=True)
def applications(paths: Paths) -> None:
    text = "org.a.Player | Player\norg.b.Notes | Notes\norg.c.Chat | Chat\n"
    write(paths.machine / "packages/flatpak.txt", text)


def test_items_show_names(paths: Paths) -> None:
    assert flatpak_items(paths)[0] == Item("org.a.Player", "Player")


def test_only_missing_and_chosen_are_installed(
    context: Context, runner: FakeRunner
) -> None:
    runner.answers = {"flatpak list": "org.a.Player\n"}
    apply_flatpak(replace(context, left_out=frozenset({"org.c.Chat"})))
    assert runner.commands == ["sudo flatpak install --system -y flathub org.b.Notes"]


def test_finished_machine(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"flatpak list": "org.a.Player\norg.b.Notes\norg.c.Chat"}
    apply_flatpak(context)
    assert runner.commands == []
