"""One panel per monitor, described in ``machine/config/kde/panels.js``."""

from ..kde.model.constant import PLASMA_SERVICE
from ..kde.utils.plasma_session import in_plasma
from ..shared.errors.model.setup_error import SetupError
from ..shared.files.utils.managed_file import back_up
from ..shared.setup.model.context import Context
from .model.constant import DIFFERENT, SAME

_LAYOUT_FILE = "plasma-org.kde.plasma.desktop-appletsrc"


def apply_panels(context: Context) -> None:
    """Rebuild the panels that differ from the description."""
    if not in_plasma(context):
        context.report.skip("panels (needs a Plasma session)")
        return
    answer = context.runner.output(*_script(context, "check"))
    if answer == SAME:
        context.report.ok("panels")
    elif answer.startswith(DIFFERENT):
        context.report.change(
            f"rebuild panels ({answer.removeprefix(DIFFERENT)})",
            lambda: _rebuild(context),
        )
    else:
        raise SetupError(f"unexpected answer from Plasma: {answer}")


def _script(context: Context, mode: str) -> tuple[str, ...]:
    """Return the command that runs the panel script inside Plasma."""
    path = context.paths.machine / "config/kde/panels.js"
    script = f"var MODE='{mode}'; {path.read_text(encoding='utf-8')}"
    method = "org.kde.PlasmaShell.evaluateScript"
    return ("qdbus-qt6", PLASMA_SERVICE, "/PlasmaShell", method, script)


def _rebuild(context: Context) -> None:
    """Replace the panels, keeping a copy of the previous layout."""
    back_up(context, context.paths.config / _LAYOUT_FILE)
    context.runner.output(*_script(context, "build"))
