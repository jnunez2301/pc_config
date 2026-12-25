"""Repositories, codecs and packages, against the real servers."""

import pytest

from pc_config.shared.files.utils.table import read_list, read_table

from .programs import REPOSITORY, run

pytestmark = pytest.mark.system
_PACKAGES = REPOSITORY / "machine/packages"


def test_repositories_and_codecs_are_applied_once() -> None:
    """Install from every repository of a clean Fedora."""
    code, output = run("./pc", "apply", "repos", "codecs")
    assert code == 0, output
    code, output = run("./pc", "status", "repos", "codecs")
    assert code == 0, output


def test_every_package_exists() -> None:
    """Resolve and download the packages without installing them."""
    names = (*read_list(_PACKAGES / "required.txt"), *read_list(_PACKAGES / "dnf.txt"))
    code, output = run("sudo", "dnf", "install", "-y", "--setopt=tsflags=test", *names)
    assert code == 0, output


@pytest.mark.parametrize(
    "application", [app for app, _ in read_table(_PACKAGES / "flatpak.txt", 2)]
)
def test_every_flathub_application_exists(application: str) -> None:
    """Look each application up."""
    code, output = run("flatpak", "remote-info", "--system", "flathub", application)
    assert code == 0, output
