"""Tests of the tablet driver."""

from pathlib import Path

import pytest

from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from pc_config.tablet.tablet import apply_tablet
from tests.fake_runner import FakeRunner
from tests.files import write


def test_installed_or_without_archive(context: Context) -> None:
    apply_tablet(context)
    (context.paths.root / "usr/lib/pentablet").mkdir(parents=True)
    apply_tablet(context)
    assert context.report.changes == []


def test_newest_archive_is_installed(context: Context, runner: FakeRunner) -> None:
    for version in ("4.0.20", "4.0.21"):
        write(context.paths.local / f"drivers/XPPenLinux-{version}.tar.gz")

    def unpack(command: tuple[str, ...]) -> None:
        write(Path(command[-1]) / "XPPen/install.sh")

    runner.effects = {"tar": unpack}
    apply_tablet(context)
    tar, install, reload, trigger = runner.commands
    assert "XPPenLinux-4.0.21.tar.gz" in tar
    assert install.startswith("sudo bash ")
    assert install.endswith("/XPPen/install.sh")
    assert reload == "sudo udevadm control --reload-rules"
    assert trigger == "sudo udevadm trigger"


def test_unexpected_archive(context: Context) -> None:
    write(context.paths.local / "drivers/XPPenLinux-5.tar.gz")
    with pytest.raises(SetupError, match=r"has no install\.sh"):
        apply_tablet(context)
