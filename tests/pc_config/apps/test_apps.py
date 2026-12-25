"""Tests of the applications with their own installers."""

from dataclasses import replace

import pytest

from pc_config.apps.apps import app_items, apply_apps
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write

_APPS = frozenset({"claude", "bun", "act", "ollama", "anki", "pycharm"})


@pytest.fixture(autouse=True)
def lists(paths: Paths) -> None:
    folder = paths.machine / "packages"
    write(folder / "bun-global.txt", "@scope/tool\n")
    write(folder / "uv-tools.txt", "translator | git+https://example.com/t\n")
    write(folder / "ollama-models.txt", "gemma\nqwen:4b\n")


def test_new_machine(context: Context, runner: FakeRunner) -> None:
    apply_apps(replace(context, left_out=_APPS - {"claude"}))
    download, script, *rest = runner.commands
    assert download.startswith("curl -fL --progress-bar https://claude.ai/install.sh")
    assert script.startswith("bash ")
    assert rest == [
        f"{context.paths.home}/.bun/bin/bun add -g @scope/tool",
        "uv tool install git+https://example.com/t",
        "ollama pull gemma",
        "ollama pull qwen:4b",
    ]


def test_a_failure_does_not_stop_the_rest(context: Context, runner: FakeRunner) -> None:
    runner.failing = {"curl"}
    apply_apps(replace(context, left_out=_APPS - {"bun", "ollama"}))
    assert [note.split(":")[1] for note in context.report.notes] == [
        " install bun",
        " install ollama",
    ]
    assert runner.commands[-1] == "ollama pull qwen:4b"


def test_finished_machine(context: Context, runner: FakeRunner) -> None:
    home = context.paths.home
    for name in (".local/bin/claude", ".local/bin/act", ".bun/bin/bun"):
        write(home / name)
    for name in (".local/bin/anki", ".local/bin/pycharm"):
        write(home / name)
    write(context.paths.root / "usr/local/bin/ollama")
    (home / ".bun/install/global/node_modules/@scope/tool").mkdir(parents=True)
    (home / ".local/share/uv/tools/translator").mkdir(parents=True)
    runner.answers = {"ollama list": "NAME ID\ngemma:latest 1\nqwen:4b 2\n"}
    apply_apps(context)
    assert context.report.changes == []


def test_everything_can_be_left_out(context: Context) -> None:
    keys = frozenset(item.key for item in app_items(context.paths))
    assert keys > _APPS
    apply_apps(replace(context, left_out=keys))
    assert context.report.changes == []
