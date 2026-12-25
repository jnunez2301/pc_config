"""Full FFmpeg and multimedia codecs, such as H.264."""

from ..shared.setup.model.context import Context
from .model.constant import CODEC_PACKAGES


def apply_codecs(context: Context) -> None:
    """Replace the reduced FFmpeg of Fedora and add the missing codecs."""
    if context.runner.succeeds("rpm", "-q", *CODEC_PACKAGES):
        context.report.ok("codecs")
    else:
        context.report.change(
            "install the full ffmpeg and codecs", lambda: _install(context)
        )


def _install(context: Context) -> None:
    """Install the codecs and the rest of the multimedia group.

    ``dnf swap`` fails when ffmpeg-free is already gone, and ``dnf update
    @multimedia`` fails when the group is not marked as installed.
    """
    dnf = ("sudo", "dnf")
    context.runner.run(*dnf, "install", "-y", "--allowerasing", *CODEC_PACKAGES)
    context.runner.run(
        *dnf,
        *("group", "install", "-y", "multimedia"),
        "--setopt=install_weak_deps=False",
        "--exclude=PackageKit-gstreamer-plugin",
    )
