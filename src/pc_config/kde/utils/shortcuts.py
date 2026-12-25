"""Global shortcuts."""

from ...shared.setup.model.context import Context
from ..model.constant import (
    CLEAR_KEYS,
    NO_KEYS,
    SHORTCUT_SERVICE,
    TAKE_EFFECT_NOW,
)
from ..model.shortcut import Shortcut
from .key_codes import key_code
from .plasma_session import is_on_bus
from .settings import read_setting, write_setting

_CALL = (
    *("busctl", "--user", "--quiet", "call", SHORTCUT_SERVICE),
    *("/kglobalaccel", "org.kde.KGlobalAccel"),
)


def ensure_shortcut(context: Context, shortcut: Shortcut) -> None:
    """Make one shortcut match the repository."""
    stored = read_setting(context, shortcut.stored_as(""))
    current, _, rest = stored.partition(",")
    name = f"shortcut {shortcut.action} ({shortcut.component})"
    if current == shortcut.keys:
        context.report.ok(f"{name}: {current}")
        return
    context.report.change(
        f"{name}: {current!r} -> {shortcut.keys!r}",
        lambda: _set(context, shortcut, rest),
    )


def _set(context: Context, shortcut: Shortcut, rest: str) -> None:
    """Store a shortcut and tell the running session about it.

    KWin keeps the shortcuts in memory and writes them back over the file, so
    changing only the file would be undone.
    """
    # Applications store "keys", and components "keys,default,description".
    value = shortcut.keys
    if not shortcut.is_application:
        value = f"{value},{rest or f'{NO_KEYS},{shortcut.description}'}"
    codes: tuple[str, ...] = CLEAR_KEYS
    if shortcut.keys != NO_KEYS:
        # One shortcut, made of up to four key presses.
        codes = ("1", "4", str(key_code(shortcut.keys)), "0", "0", "0")
    write_setting(context, shortcut.stored_as(value))
    if not is_on_bus(context, SHORTCUT_SERVICE):
        return
    owner = ("4", shortcut.component, shortcut.action)
    if shortcut.is_application:
        texts = (shortcut.description, shortcut.description)
        context.runner.run(*_CALL, "doRegister", "as", *owner, *texts)
        context.runner.run(
            *(*_CALL, "setShortcutKeys", "asa(ai)u"),
            *(*owner, *texts, *codes, TAKE_EFFECT_NOW),
        )
    else:
        context.runner.run(
            *(*_CALL, "setForeignShortcutKeys", "asa(ai)"),
            *(*owner, "", "", *codes),
        )
