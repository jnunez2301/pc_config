"""Guided installation: choose, review, confirm and apply."""

from collections.abc import Sequence
from dataclasses import replace

from ..shared.errors.model.exit_code import ExitCode
from ..shared.report.model.report import Report
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from ..shared.setup.model.selection import Selection
from ..shared.setup.model.step import Step
from ..shared.setup.utils.selection_file import read_selection, write_selection
from ..shared.setup.utils.step_runner import run_steps, summarize
from .model.constant import WELCOME
from .model.scope import Scope
from .utils.questions import ask_confirmation, ask_left_out, ask_scope


def run_wizard(context: Context, steps: Sequence[Step]) -> ExitCode:
    """Guide the user through the installation."""
    context.report.line(WELCOME)
    selection = _choose(context.paths, steps)
    chosen = [step for step in steps if step.name not in selection.steps]

    context.report.line("\nLooking at what this machine needs...")
    review = replace(context, report=Report(check=True, brief=True))
    failed = run_steps(review, chosen, selection)
    changes = len(review.report.changes)
    if not changes and not failed:
        write_selection(context.paths, selection)
        context.report.line("\nNothing to do: everything you chose is in place.")
        return ExitCode.OK
    context.report.line(
        "\nLater steps can add more once earlier ones have installed their programs."
    )
    if not ask_confirmation(f"Apply these changes ({changes})?"):
        context.report.line("Nothing was changed.")
        return ExitCode.OK
    # Saved first, so that a run that stops halfway can continue with ./pc apply.
    write_selection(context.paths, selection)
    return summarize(context, run_steps(context, chosen, selection))


def _choose(paths: Paths, steps: Sequence[Step]) -> Selection:
    """Ask what to leave out."""
    previous = read_selection(paths)
    scopes = [Scope.EVERYTHING, Scope.CUSTOM]
    if previous != Selection():
        scopes.insert(0, Scope.PREVIOUS)
    scope = ask_scope(scopes)
    if scope is Scope.CUSTOM:
        return _customize(paths, steps, previous)
    return previous if scope is Scope.PREVIOUS else Selection()


def _customize(paths: Paths, steps: Sequence[Step], previous: Selection) -> Selection:
    """Ask for the steps, then for the items of each one."""
    left_out = ask_left_out(
        "Which parts?",
        [Item(step.name, f"{step.name:<9} {step.description}") for step in steps],
        previous.steps,
    )
    # Choices inside a part that is left out now are kept for another time.
    items = dict(previous.items)
    for step in steps:
        available = step.items(paths)
        if step.name not in left_out and available:
            items[step.name] = ask_left_out(
                f"{step.description}:", available, previous.left_out(step.name)
            )
    return Selection(left_out, items)
