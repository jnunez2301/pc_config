"""Tests of the codecs."""

from pc_config.codecs.codecs import apply_codecs
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner


def test_codecs_are_installed_once(context: Context, runner: FakeRunner) -> None:
    apply_codecs(context)
    packages, group = runner.commands
    assert packages.startswith("sudo dnf install -y --allowerasing ffmpeg")
    assert group.startswith("sudo dnf group install -y multimedia")
    runner.answers = {"rpm -q": ""}
    apply_codecs(context)
    assert len(runner.commands) == 2
