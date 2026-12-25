"""NVIDIA driver from RPM Fusion."""

import re

from ..shared.setup.model.context import Context
from .model.constant import DRIVER_PACKAGES

_NVIDIA_GPU = re.compile(r"(vga|3d).*nvidia", re.IGNORECASE)


def apply_nvidia(context: Context) -> None:
    """Install the driver if there is an NVIDIA GPU."""
    if not _NVIDIA_GPU.search(context.runner.output("lspci")):
        context.report.skip("no NVIDIA GPU")
        return
    if "SecureBoot enabled" in context.runner.output_or_empty("mokutil", "--sb-state"):
        context.report.note(
            "Secure Boot is on: the NVIDIA module will not load until you disable it"
            " or enroll the akmods key"
        )
    if context.runner.succeeds("rpm", "-q", *DRIVER_PACKAGES):
        context.report.ok("NVIDIA driver")
    else:
        context.report.change("install the NVIDIA driver", lambda: _install(context))


def _install(context: Context) -> None:
    """Install the driver and build its module before the next boot."""
    context.runner.run("sudo", "dnf", "install", "-y", *DRIVER_PACKAGES)
    context.runner.run("sudo", "akmods", "--force")
    context.report.note("NVIDIA driver installed: reboot, then check with nvidia-smi")
