"""Tests of the key codes, with values read from a running KDE."""

import pytest

from pc_config.kde.utils.key_codes import key_code
from pc_config.shared.errors.model.setup_error import SetupError


@pytest.mark.parametrize(
    ("keys", "code"),
    [
        ("Shift+F11", 50331706),
        ("Meta+V", 268435542),
        ("Meta+R", 268435538),
        ("Meta+Up", 285212691),
        ("Ctrl+1", 0x04000031),
    ],
)
def test_codes(keys: str, code: int) -> None:
    assert key_code(keys) == code


@pytest.mark.parametrize("keys", ["Super+V", "Meta+v", "Meta+", "Meta+ñ"])
def test_unknown_keys(keys: str) -> None:
    with pytest.raises(SetupError, match="unknown key"):
        key_code(keys)
