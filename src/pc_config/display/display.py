"""Resolution, refresh rate and position of the monitors."""

import json

from ..kde.utils.plasma_session import in_plasma
from ..shared.files.utils.table import read_table
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from .model.monitor import Monitor
from .model.screen_state import ScreenOutput, ScreenState


def display_items(paths: Paths) -> tuple[Item, ...]:
    """List the monitors."""
    return tuple(
        Item(monitor.output, f"{monitor.output}: {monitor.mode} at {monitor.position}")
        for monitor in _monitors(paths)
    )


def apply_display(context: Context) -> None:
    """Set up the monitors that are connected, all at once."""
    if not in_plasma(context):
        context.report.skip("monitors (needs a Plasma session)")
        return
    state: ScreenState = json.loads(context.runner.output("kscreen-doctor", "-j"))
    connected = {
        output["name"]: _current(output)
        for output in state["outputs"]
        if output["connected"]
    }
    options: list[str] = []
    for monitor in _monitors(context.paths):
        if not context.wants(monitor.output):
            continue
        if monitor.output not in connected:
            context.report.skip(f"{monitor.output} (not connected)")
        elif connected[monitor.output] == monitor:
            context.report.ok(f"{monitor.output} {monitor.mode} {monitor.position}")
        else:
            options.extend(monitor.options)
    if options:
        context.report.change(
            f"monitors: {' '.join(options)}",
            lambda: context.runner.run("kscreen-doctor", *options),
        )


def _monitors(paths: Paths) -> tuple[Monitor, ...]:
    """Read the monitors of the repository."""
    return tuple(
        Monitor(output, mode, position, priority)
        for output, mode, position, priority in read_table(
            paths.machine / "config/display.conf", 4
        )
    )


def _current(output: ScreenOutput) -> Monitor:
    """Describe how a connected monitor is used now."""
    names = {mode["id"]: mode["name"] for mode in output["modes"]}
    position = output["pos"]
    return Monitor(
        output["name"],
        names.get(output["currentModeId"], ""),
        f"{position['x']},{position['y']}",
        str(output["priority"]),
    )
