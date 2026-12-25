"""Applications from Flathub."""

from ..shared.files.utils.table import read_table
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths

_LIST = "packages/flatpak.txt"


def flatpak_items(paths: Paths) -> tuple[Item, ...]:
    """List the applications."""
    return tuple(Item(app, name) for app, name in read_table(paths.machine / _LIST, 2))


def apply_flatpak(context: Context) -> None:
    """Install the missing applications."""
    installed = context.runner.output(
        "flatpak", "list", "--app", "--columns=application"
    ).split()
    listed = read_table(context.paths.machine / _LIST, 2)
    wanted = [app for app, _ in listed if context.wants(app)]
    missing = [app for app in wanted if app not in installed]
    context.report.ok(f"{len(wanted) - len(missing)} of {len(wanted)} apps installed")
    if missing:
        install = ("sudo", "flatpak", "install", "--system", "-y", "flathub")
        context.report.change(
            f"install {' '.join(missing)}",
            lambda: context.runner.run(*install, *missing),
        )
