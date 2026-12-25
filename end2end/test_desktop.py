"""The desktop is set up, and stays that way after logging in again."""

from pathlib import Path

from .desktop import desktop, evaluate, shortcut_keys
from .programs import run, wait_for

_STEPS = ("dotfiles", "kde", "panels")
_LAUNCHERS = """
panels().forEach(function (p) {
    var tasks = p.widgets("org.kde.plasma.icontasks")[0];
    tasks.currentConfigGroup = ["General"];
    print(tasks.readConfig("launchers"));
});
"""


def test_desktop(tmp_path: Path) -> None:
    """Apply in a first session, and check again in a second one."""
    first, second = tmp_path / "first", tmp_path / "second"
    first.mkdir()
    second.mkdir()
    with desktop(first) as env:
        code, output = run("./pc", "apply", *_STEPS, env=env)
        assert code == 0, output
        wait_for(lambda: run("./pc", "status", *_STEPS, env=env)[0] == 0, "no changes")
    with desktop(second) as env:
        code, output = run("./pc", "status", *_STEPS, env=env)
        assert code == 0, output
        # Shift+F11, Super+V and Super+Up.
        assert "50331706" in shortcut_keys("cycle-audio-output.desktop", "_launch", env)
        assert "268435542" in shortcut_keys("clip-paste.desktop", "_launch", env)
        assert "285212691" in shortcut_keys("kwin", "DoubleTapMaximize", env)
        wait_for(lambda: run("pgrep", "-x", "fcitx5")[0] == 0, "Fcitx5")
        # Chrome and Spotify are not installed here, so they must not be pinned.
        launchers = evaluate(_LAUNCHERS, env)
        assert "filemanager" in launchers
        assert "chrome" not in launchers
        assert "spotify" not in launchers
