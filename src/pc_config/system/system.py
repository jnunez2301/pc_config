"""Language, console and X11 keymap, and time zone."""

from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from .model.constant import KEYMAP, LANGUAGE, TIME_ZONE


def system_items(_: Paths) -> tuple[Item, ...]:
    """List the regional settings."""
    return (
        Item("language", f"Language: {LANGUAGE}"),
        Item("keymap", f"Keyboard: {KEYMAP}"),
        Item("time-zone", f"Time zone: {TIME_ZONE}"),
    )


def apply_system(context: Context) -> None:
    """Set the regional settings."""
    status = context.runner.output("localectl", "status")
    zone = context.runner.output("timedatectl", "show", "-p", "Timezone", "--value")
    if context.wants("language"):
        _ensure(
            context,
            f"language {LANGUAGE}",
            f"LANG={LANGUAGE}" in status,
            ("localectl", "set-locale", f"LANG={LANGUAGE}"),
        )
    if context.wants("keymap"):
        lines = [line.strip() for line in status.splitlines()]
        _ensure(
            context,
            f"keymap {KEYMAP}",
            f"VC Keymap: {KEYMAP}" in lines,
            ("localectl", "set-keymap", KEYMAP),
        )
    if context.wants("time-zone"):
        _ensure(
            context,
            f"time zone {TIME_ZONE}",
            zone == TIME_ZONE,
            ("timedatectl", "set-timezone", TIME_ZONE),
        )


def _ensure(context: Context, text: str, done: bool, command: tuple[str, ...]) -> None:
    """Run a command as root unless its result is already in place."""
    if done:
        context.report.ok(text)
    else:
        context.report.change(
            f"set {text}", lambda: context.runner.run("sudo", *command)
        )
