"""Tests of the extensions."""

from dataclasses import replace

import pytest

from pc_config.editor.editor import apply_editor, editor_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write


@pytest.fixture(autouse=True)
def extensions(paths: Paths) -> None:
    write(paths.machine / "packages/codium-extensions.txt", "a.One\nb.two\nc.three\n")


def test_without_the_editor(context: Context) -> None:
    apply_editor(context)
    assert context.report.changes == []


def test_one_failure_does_not_stop_the_rest(
    context: Context, runner: FakeRunner
) -> None:
    runner.programs = {"codium"}
    runner.answers = {"codium --list-extensions": "A.one"}
    runner.failing = {"codium --install-extension b.two"}
    apply_editor(context)
    assert runner.commands == [
        "codium --install-extension b.two",
        "codium --install-extension c.three",
    ]
    assert context.report.notes == ["failed: install b.two: codium failed"]


def test_left_out_extensions(context: Context, runner: FakeRunner) -> None:
    runner.programs = {"codium"}
    runner.answers = {"codium --list-extensions": "a.one"}
    assert editor_items(context.paths)[1] == Item("b.two", "b.two")
    apply_editor(replace(context, left_out=frozenset({"b.two", "c.three"})))
    assert runner.commands == []
