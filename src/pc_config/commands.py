"""Run the requested command."""

import sys
from dataclasses import replace
from typing import assert_never

from .arguments.model.arguments import Arguments
from .arguments.model.command import Command
from .dotfiles.utils.capture import capture_dotfiles
from .shared.command.model.command_runner import CommandRunner
from .shared.errors.model.exit_code import ExitCode
from .shared.errors.model.setup_error import SetupError
from .shared.report.model.report import Report
from .shared.setup.model.context import Context
from .shared.setup.model.paths import Paths
from .shared.setup.utils.local_settings import read_local_settings
from .shared.setup.utils.selection_file import read_selection
from .shared.setup.utils.step_runner import run_steps, summarize
from .steps import STEPS
from .wizard.wizard import run_wizard


def run_command(arguments: Arguments, paths: Paths, runner: CommandRunner) -> ExitCode:
    """Run the command and return the exit code."""
    report = Report(check=arguments.command is Command.STATUS)
    context = Context(paths, runner, report, read_local_settings(paths))
    match arguments.command:
        case Command.SETUP:
            if not sys.stdin.isatty():
                raise SetupError("the guided setup needs a terminal: use ./pc apply")
            return run_wizard(context, STEPS)
        case Command.STATUS | Command.APPLY:
            selection = read_selection(paths)
            chosen = arguments.steps or tuple(
                step for step in STEPS if step.name not in selection.steps
            )
            return summarize(context, run_steps(context, chosen, selection))
        case Command.CAPTURE:
            left_out = read_selection(paths).left_out("dotfiles")
            capture_dotfiles(replace(context, left_out=left_out))
            return ExitCode.OK
        case Command.LIST:
            for step in STEPS:
                report.line(f"{step.name:<9} {step.description}")
            return ExitCode.OK
        case _:
            # mypy reports a command that has no case above.
            assert_never(arguments.command)
