"""Tests of the regional settings."""

from dataclasses import replace

from pc_config.shared.setup.model.context import Context
from pc_config.system.system import apply_system, system_items
from tests.fake_runner import FakeRunner


def test_right_values_are_left_alone(context: Context, runner: FakeRunner) -> None:
    status = "System Locale: LANG=es_ES.UTF-8\n    VC Keymap: es\n"
    runner.answers = {"localectl": status, "timedatectl": "Europe/Madrid"}
    apply_system(context)
    assert runner.commands == []


def test_wrong_values_are_set(context: Context, runner: FakeRunner) -> None:
    # "es-dvorak" also starts with "es".
    status = "System Locale: LANG=en_US.UTF-8\n    VC Keymap: es-dvorak\n"
    runner.answers = {"localectl": status, "timedatectl": "UTC"}
    apply_system(context)
    assert runner.commands == [
        "sudo localectl set-locale LANG=es_ES.UTF-8",
        "sudo localectl set-keymap es",
        "sudo timedatectl set-timezone Europe/Madrid",
    ]


def test_everything_can_be_left_out(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"localectl": "", "timedatectl": ""}
    keys = frozenset(item.key for item in system_items(context.paths))
    apply_system(replace(context, left_out=keys))
    assert runner.commands == []
