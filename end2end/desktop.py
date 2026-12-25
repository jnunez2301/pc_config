"""A virtual Plasma desktop with two monitors."""

import os
import subprocess
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path

from .programs import run, wait_for

_KWIN = (
    *("kwin_wayland", "--virtual", "--width", "1920", "--height", "1080"),
    *("--output-count", "2", "--socket", "wayland-test", "--no-lockscreen"),
)
_SHARED = ("WAYLAND_DISPLAY", "QT_QPA_PLATFORM", "XDG_CURRENT_DESKTOP")


@contextmanager
def desktop(folder: Path) -> Iterator[Mapping[str, str]]:
    """Log in, give the environment of the session, and log out."""
    folder.chmod(0o700)
    env = {
        "XDG_RUNTIME_DIR": str(folder),
        "XDG_CURRENT_DESKTOP": "KDE",
        "XDG_SESSION_TYPE": "wayland",
        "KDE_FULL_SESSION": "true",
        "KDE_SESSION_VERSION": "6",
        "DBUS_SESSION_BUS_ADDRESS": f"unix:path={folder}/bus",
    }
    processes: list[subprocess.Popen[bytes]] = []

    def start(*command: str) -> None:
        with (folder / f"{command[0]}.log").open("wb") as log:
            processes.append(
                subprocess.Popen(
                    command, env={**os.environ, **env}, stdout=log, stderr=log
                )
            )

    def is_on_bus(service: str) -> bool:
        return run("busctl", "--user", "status", service, env=env)[0] == 0

    def has_panels() -> bool:
        return evaluate("print(panels().length)", env) not in ("", "0")

    try:
        start("dbus-daemon", "--session", f"--address=unix:path={folder}/bus")
        wait_for((folder / "bus").exists, "session bus")
        start(*_KWIN)
        wait_for(lambda: is_on_bus("org.kde.KWin"), "KWin")
        env |= {"WAYLAND_DISPLAY": "wayland-test", "QT_QPA_PLATFORM": "wayland"}
        run("dbus-update-activation-environment", *_SHARED, env=env)
        start("plasmashell", "--no-respawn")
        wait_for(lambda: is_on_bus("org.kde.plasmashell"), "Plasma")
        wait_for(has_panels, "panels")
        yield env
    finally:
        for process in reversed(processes):
            process.terminate()
            process.wait(30)


def evaluate(script: str, env: Mapping[str, str]) -> str:
    """Run a script inside Plasma, and return what it prints."""
    method = "org.kde.PlasmaShell.evaluateScript"
    command = ("qdbus-qt6", "org.kde.plasmashell", "/PlasmaShell", method, script)
    code, output = run(*command, env=env)
    return output.strip() if code == 0 else ""


def shortcut_keys(component: str, action: str, env: Mapping[str, str]) -> list[str]:
    """Return the numbers of the keys that the session uses for an action."""
    _, output = run(
        *("busctl", "--user", "call", "org.kde.kglobalaccel", "/kglobalaccel"),
        *("org.kde.KGlobalAccel", "shortcutKeys", "as"),
        *("4", component, action, "", ""),
        env=env,
    )
    return output.split()
