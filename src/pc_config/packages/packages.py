"""RPM packages, from repositories and from download links."""

from ..shared.files.utils.table import read_list, read_sections, read_table
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths

_LINKS_GROUP = "Downloaded from their website"


def package_items(paths: Paths) -> tuple[Item, ...]:
    """List the packages by category."""
    folder = paths.machine / "packages"
    listed = tuple(
        Item(name, name, section.title)
        for section in read_sections(folder / "dnf.txt")
        for name in section.lines
    )
    links = read_table(folder / "rpm-urls.txt", 2)
    return listed + tuple(Item(name, name, _LINKS_GROUP) for name, _ in links)


def apply_packages(context: Context) -> None:
    """Install the missing packages."""
    folder = context.paths.machine / "packages"
    chosen = [name for name in read_list(folder / "dnf.txt") if context.wants(name)]
    wanted = [*read_list(folder / "required.txt"), *chosen]
    missing = [name for name in wanted if not _is_installed(context, name)]
    installed = len(wanted) - len(missing)
    context.report.ok(f"{installed} of {len(wanted)} packages installed")
    if missing:
        context.report.change(
            f"install {' '.join(missing)}",
            lambda: context.runner.run("sudo", "dnf", "install", "-y", *missing),
        )
    for name, url in read_table(folder / "rpm-urls.txt", 2):
        if context.wants(name):
            _ensure_from_link(context, name, url)


def _ensure_from_link(context: Context, name: str, url: str) -> None:
    """Install a package that no repository has."""
    if _is_installed(context, name):
        context.report.ok(name)
    else:
        context.report.change(
            f"install {name}",
            lambda: context.runner.run("sudo", "dnf", "install", "-y", url),
        )


def _is_installed(context: Context, name: str) -> bool:
    """Tell whether an RPM package is installed."""
    return context.runner.succeeds("rpm", "-q", name)
