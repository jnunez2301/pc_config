"""XPPen tablet driver, from an archive the user downloaded."""

import tempfile
from pathlib import Path

from ..shared.errors.model.setup_error import SetupError
from ..shared.setup.model.context import Context
from .model.constant import ARCHIVES, INSTALLED_FOLDER


def apply_tablet(context: Context) -> None:
    """Install the driver if its archive is in ``machine/local/drivers``."""
    if (context.paths.root / INSTALLED_FOLDER).is_dir():
        context.report.ok("XPPen driver")
        return
    archives = sorted(context.paths.local.glob(ARCHIVES))
    if not archives:
        context.report.skip("XPPen driver (no archive in machine/local/drivers)")
        return
    context.report.change(
        f"install {archives[-1].name}", lambda: _install(context, archives[-1])
    )


def _install(context: Context, archive: Path) -> None:
    """Run the installer of the archive and load its device rules."""
    with tempfile.TemporaryDirectory() as folder:
        context.runner.run("tar", "-xzf", str(archive), "-C", folder)
        installers = sorted(Path(folder).rglob("install.sh"))
        if not installers:
            raise SetupError(f"{archive.name} has no install.sh")
        context.runner.run("sudo", "bash", str(installers[0]))
    context.runner.run("sudo", "udevadm", "control", "--reload-rules")
    context.runner.run("sudo", "udevadm", "trigger")
