"""Extensions of VSCodium."""

from ..shared.files.utils.table import read_list
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths

_LIST = "packages/codium-extensions.txt"


def editor_items(paths: Paths) -> tuple[Item, ...]:
    """List the extensions."""
    return tuple(Item(name, name) for name in read_list(paths.machine / _LIST))


def apply_editor(context: Context) -> None:
    """Install the missing extensions."""
    if not context.runner.exists("codium"):
        context.report.skip("VSCodium is not installed")
        return
    listed = context.runner.output("codium", "--list-extensions").lower().split()
    for name in read_list(context.paths.machine / _LIST):
        if not context.wants(name):
            continue
        if name.lower() in listed:
            context.report.ok(name)
        else:
            _install(context, name)


def _install(context: Context, name: str) -> None:
    """Install one extension. One that fails does not stop the rest."""
    context.report.change(
        f"install {name}",
        lambda: context.runner.run("codium", "--install-extension", name),
        optional=True,
    )
