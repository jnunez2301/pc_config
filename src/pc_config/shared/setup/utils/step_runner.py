"""Running of the steps."""

import logging
from collections.abc import Iterable
from dataclasses import replace

from ...errors.model.exit_code import ExitCode
from ...errors.model.setup_error import SetupError
from ...report.model.constant import BOLD, RESET
from ..model.context import Context
from ..model.selection import Selection
from ..model.step import Step

logger = logging.getLogger(__name__)


def run_steps(
    context: Context, steps: Iterable[Step], selection: Selection
) -> tuple[str, ...]:
    """Run steps and return the names of those that failed.

    One that fails does not stop the others.
    """
    failed = []
    for step in steps:
        context.report.title(step.name)
        try:
            step.apply(replace(context, left_out=selection.left_out(step.name)))
        except (SetupError, OSError) as error:
            logger.exception("Step %s failed", step.name)
            context.report.line(f"  failed: {error}")
            failed.append(step.name)
    return tuple(failed)


def summarize(context: Context, failed: tuple[str, ...]) -> ExitCode:
    """Print what the user has to know at the end, and return the exit code."""
    report = context.report
    count = len(report.changes)
    report.title("summary")
    if report.notes:
        report.line(f"{BOLD}Needs your attention:{RESET}")
        for note in report.notes:
            report.line(f"  - {note}")
    outcome = "pending" if report.check else "made"
    report.line(f"{count} {'change' if count == 1 else 'changes'} {outcome}.")
    if context.paths.backup.is_dir():
        report.line(f"Replaced files were backed up to {context.paths.backup}")
    if failed:
        names = " ".join(failed)
        report.line(f"Failed: {names}. Fix the cause, then: ./pc apply {names}")
        return ExitCode.FAILED
    return ExitCode.PENDING if report.check and count else ExitCode.OK
