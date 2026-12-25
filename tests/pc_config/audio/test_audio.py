"""Tests of the sound cards."""

import json
from dataclasses import replace

import pytest

from pc_config.audio.audio import apply_audio, audio_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write

_CARDS = json.dumps(
    [
        {"name": "usb-Mic-00", "active_profile": "input"},
        {"name": "pci-0000", "active_profile": "output"},
    ]
)


@pytest.fixture(autouse=True)
def cards(paths: Paths) -> None:
    write(paths.machine / "config/audio.conf", "Mic | input\npci | off\nHat | off\n")


def test_without_audio_session(context: Context) -> None:
    apply_audio(context)
    assert context.report.changes == []


def test_wrong_profile_is_set(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"pactl": _CARDS}
    apply_audio(context)
    assert runner.commands == ["pactl set-card-profile pci-0000 off"]


def test_left_out_card(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"pactl": _CARDS}
    assert audio_items(context.paths)[1] == Item("pci", "pci: off")
    apply_audio(replace(context, left_out=frozenset({"pci"})))
    assert runner.commands == []
