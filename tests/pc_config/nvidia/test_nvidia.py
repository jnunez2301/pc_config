"""Tests of the NVIDIA driver."""

from pc_config.nvidia.nvidia import apply_nvidia
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner

_GPU = "01:00.0 VGA compatible controller: NVIDIA Corporation GB205"


def test_other_gpu_is_skipped(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"lspci": "VGA: AMD\nAudio device: NVIDIA Corporation"}
    apply_nvidia(context)
    assert context.report.changes == []


def test_driver_is_built_before_the_reboot(
    context: Context, runner: FakeRunner
) -> None:
    runner.answers = {"lspci": _GPU, "mokutil": "SecureBoot enabled"}
    apply_nvidia(context)
    assert runner.commands[0].startswith("sudo dnf install -y akmod-nvidia")
    assert runner.commands[1] == "sudo akmods --force"
    secure_boot, reboot = context.report.notes
    assert "Secure Boot is on" in secure_boot
    assert "reboot" in reboot


def test_installed_driver_is_left_alone(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"lspci": _GPU, "rpm -q": ""}
    apply_nvidia(context)
    assert runner.commands == []
    assert context.report.notes == []
