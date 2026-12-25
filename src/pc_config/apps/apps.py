"""Applications with their own installers, and what they install in turn.

These get the latest version. Once installed they are left alone.
"""

import tempfile
from pathlib import Path

from ..shared.files.utils.table import read_list, read_table
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from .model.app import App
from .utils.installers import (
    install_act,
    install_anki,
    install_bun,
    install_claude,
    install_ollama,
    install_pycharm,
)

_APPS = (
    App("claude", "Claude Code", ".local/bin/claude", install_claude),
    App("bun", "bun", ".bun/bin/bun", install_bun),
    App("act", "act (GitHub workflows)", ".local/bin/act", install_act),
    App("ollama", "Ollama", "/usr/local/bin/ollama", install_ollama),
    App("anki", "Anki", ".local/bin/anki", install_anki),
    App("pycharm", "PyCharm", ".local/bin/pycharm", install_pycharm),
)
_BUN_LIST = "packages/bun-global.txt"
_MODEL_LIST = "packages/ollama-models.txt"
_UV_LIST = "packages/uv-tools.txt"


def app_items(paths: Paths) -> tuple[Item, ...]:
    """List the applications, tools and models."""
    folder = paths.machine
    return (
        *(Item(app.name, app.label, "Applications") for app in _APPS),
        *(
            Item(f"bun:{name}", name, "Installed with bun")
            for name in read_list(folder / _BUN_LIST)
        ),
        *(
            Item(f"uv:{name}", name, "Installed with uv")
            for name, _ in read_table(folder / _UV_LIST, 2)
        ),
        *(
            Item(f"ollama:{name}", name, "Ollama models")
            for name in read_list(folder / _MODEL_LIST)
        ),
    )


def apply_apps(context: Context) -> None:
    """Install what is missing. One failure does not stop the rest."""
    for app in _APPS:
        if context.wants(app.name):
            _ensure_app(context, app)
    _ensure_bun_packages(context)
    _ensure_uv_tools(context)
    _ensure_models(context)


def _ensure_app(context: Context, app: App) -> None:
    """Install one application."""
    installed = Path(app.installed)
    if installed.is_absolute():
        path = context.paths.root / installed.relative_to("/")
    else:
        path = context.paths.home / installed
    if path.exists():
        context.report.ok(app.name)
        return

    def install() -> None:
        with tempfile.TemporaryDirectory() as folder:
            app.install(context, Path(folder))

    context.report.change(f"install {app.name}", install, optional=True)


def _ensure_bun_packages(context: Context) -> None:
    """Install the global packages of bun."""
    bun = context.paths.home / ".bun"
    for name in read_list(context.paths.machine / _BUN_LIST):
        if context.wants(f"bun:{name}"):
            _ensure(
                context,
                f"bun: {name}",
                (bun / "install/global/node_modules" / name).is_dir(),
                (str(bun / "bin/bun"), "add", "-g", name),
            )


def _ensure_uv_tools(context: Context) -> None:
    """Install the tools of uv."""
    tools = context.paths.home / ".local/share/uv/tools"
    for name, source in read_table(context.paths.machine / _UV_LIST, 2):
        if context.wants(f"uv:{name}"):
            _ensure(
                context,
                f"uv: {name}",
                (tools / name).is_dir(),
                ("uv", "tool", "install", source),
            )


def _ensure_models(context: Context) -> None:
    """Download the Ollama models."""
    lines = context.runner.output_or_empty("ollama", "list").splitlines()
    installed = {line.split()[0] for line in lines if line.strip()}
    for name in read_list(context.paths.machine / _MODEL_LIST):
        if context.wants(f"ollama:{name}"):
            tagged = name if ":" in name else f"{name}:latest"
            _ensure(
                context,
                f"ollama: {name}",
                tagged in installed,
                ("ollama", "pull", name),
            )


def _ensure(context: Context, text: str, done: bool, command: tuple[str, ...]) -> None:
    """Run an installation unless it is already done."""
    if done:
        context.report.ok(text)
    else:
        context.report.change(
            f"install {text}", lambda: context.runner.run(*command), optional=True
        )
