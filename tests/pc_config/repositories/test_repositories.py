"""Tests of the repositories."""

from pc_config.repositories.repositories import apply_repositories
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner
from tests.files import write


def test_new_machine(context: Context, runner: FakeRunner) -> None:
    write(context.paths.machine / "config/yum.repos.d/brave.repo", "[brave]")
    runner.answers = {"rpm -E": "45", "flatpak remotes": "fedora"}
    apply_repositories(context)
    free, nonfree, brave, flathub = runner.commands
    assert free.endswith("/free/fedora/rpmfusion-free-release-45.noarch.rpm")
    assert nonfree.endswith("/nonfree/fedora/rpmfusion-nonfree-release-45.noarch.rpm")
    assert brave.endswith(f"{context.paths.root}/etc/yum.repos.d/brave.repo")
    assert flathub.startswith("sudo flatpak remote-add --system --if-not-exists")


def test_finished_machine(context: Context, runner: FakeRunner) -> None:
    runner.answers = {
        "rpm -E": "45",
        "rpm -q": "",
        "flatpak remotes": "fedora\nflathub",
    }
    apply_repositories(context)
    assert runner.commands == []
