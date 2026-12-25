"""Tests of the RPM packages."""

from dataclasses import replace

import pytest

from pc_config.packages.packages import apply_packages, package_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.item import Item
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write


@pytest.fixture(autouse=True)
def lists(paths: Paths) -> None:
    folder = paths.machine / "packages"
    write(folder / "dnf.txt", "# Browsers\nchrome\nbrave\n")
    write(folder / "required.txt", "curl\n")
    write(folder / "rpm-urls.txt", "dbeaver | https://example.com/d.rpm\n")


def test_items_do_not_offer_required_packages(paths: Paths) -> None:
    assert package_items(paths) == (
        Item("chrome", "chrome", "Browsers"),
        Item("brave", "brave", "Browsers"),
        Item("dbeaver", "dbeaver", "Downloaded from their website"),
    )


def test_only_missing_packages_are_installed(
    context: Context, runner: FakeRunner
) -> None:
    runner.answers = {"rpm -q chrome": ""}
    apply_packages(context)
    assert runner.commands == [
        "sudo dnf install -y curl brave",
        "sudo dnf install -y https://example.com/d.rpm",
    ]


def test_finished_machine(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"rpm -q": ""}
    apply_packages(context)
    assert runner.commands == []


def test_left_out_packages(context: Context, runner: FakeRunner) -> None:
    apply_packages(replace(context, left_out=frozenset({"chrome", "brave", "dbeaver"})))
    assert runner.commands == ["sudo dnf install -y curl"]
