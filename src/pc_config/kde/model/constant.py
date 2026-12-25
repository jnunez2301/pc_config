"""Names used by KDE."""

CLEAR_KEYS = ("0",)
KEY_CODES = {
    "Shift": 0x02000000,
    "Ctrl": 0x04000000,
    "Alt": 0x08000000,
    "Meta": 0x10000000,
    "Space": 0x20,
    "Left": 0x01000012,
    "Up": 0x01000013,
    "Right": 0x01000014,
    "Down": 0x01000015,
    **{f"F{number}": 0x01000030 + number - 1 for number in range(1, 36)},
}
KWIN_SERVICE = "org.kde.KWin"
NO_KEYS = "none"
PLASMA_SERVICE = "org.kde.plasmashell"
SHORTCUT_FILE = "kglobalshortcutsrc"
SHORTCUT_SERVICE = "org.kde.kglobalaccel"
THEME = "org.fedoraproject.fedoradark.desktop"
# SetPresent | NoAutoloading: active at once, replacing the previous keys.
TAKE_EFFECT_NOW = "6"
UNSET = "__unset__"
