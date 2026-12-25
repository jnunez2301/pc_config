"""RPM Fusion, vendor repositories and Flathub."""

from ..shared.files.utils.managed_file import ensure_root_file, files_in
from ..shared.setup.model.context import Context

_RPM_FUSION = "https://download1.rpmfusion.org"
_FLATHUB = "https://dl.flathub.org/repo/flathub.flatpakrepo"


def apply_repositories(context: Context) -> None:
    """Enable every repository that later steps install from."""
    version = context.runner.output("rpm", "-E", "%fedora")
    for kind in ("free", "nonfree"):
        _ensure_rpm_fusion(context, kind, version)
    for source in files_in(context.paths.machine / "config/yum.repos.d"):
        target = context.paths.root / "etc/yum.repos.d" / source.name
        ensure_root_file(context, source, target)
    remotes = context.runner.output(
        "flatpak", "remotes", "--system", "--columns=name"
    ).split()
    if "flathub" in remotes:
        context.report.ok("flathub")
    else:
        add = ("sudo", "flatpak", "remote-add", "--system", "--if-not-exists")
        context.report.change(
            "enable flathub", lambda: context.runner.run(*add, "flathub", _FLATHUB)
        )


def _ensure_rpm_fusion(context: Context, kind: str, version: str) -> None:
    """Enable one of the two RPM Fusion repositories."""
    package = f"rpmfusion-{kind}-release"
    if context.runner.succeeds("rpm", "-q", package):
        context.report.ok(f"rpmfusion-{kind}")
        return
    url = f"{_RPM_FUSION}/{kind}/fedora/{package}-{version}.noarch.rpm"
    context.report.change(
        f"enable rpmfusion-{kind}",
        lambda: context.runner.run("sudo", "dnf", "install", "-y", url),
    )
