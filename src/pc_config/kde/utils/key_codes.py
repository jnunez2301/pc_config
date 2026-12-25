"""Key codes of Qt."""

from ...shared.errors.model.setup_error import SetupError
from ..model.constant import KEY_CODES


def key_code(keys: str) -> int:
    """Convert ``Meta+Shift+R`` into the number that Qt uses for it."""
    code = 0
    for name in keys.split("+"):
        if name in KEY_CODES:
            code |= KEY_CODES[name]
        elif len(name) == 1 and name.isascii() and (name.isupper() or name.isdigit()):
            code |= ord(name)
        else:
            raise SetupError(f"unknown key {name!r} in shortcut {keys!r}")
    return code
