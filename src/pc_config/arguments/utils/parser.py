"""Parsing of the command line."""

import argparse
from collections.abc import Sequence

from ...shared.setup.model.step import Step
from ...steps import STEPS
from ..model.arguments import Arguments
from ..model.command import Command

_STEPS_BY_NAME = {step.name: step for step in STEPS}
_HELP = {
    Command.SETUP: "guided installation: choose, review and apply (default)",
    Command.STATUS: "show what differs from the repository, changing nothing",
    Command.APPLY: "make this machine match the repository, without questions",
    Command.CAPTURE: "copy edited dotfiles back into the repository",
    Command.LIST: "list the steps",
}


def parse_arguments(argv: Sequence[str] | None = None) -> Arguments:
    """Parse the arguments, or end the program with a usage error."""
    parser = argparse.ArgumentParser(
        prog="./pc", description="Set up a Fedora KDE workstation."
    )
    parser.set_defaults(command=Command.SETUP, steps=[])
    _add_verbose(parser, default=False)
    commands = parser.add_subparsers(metavar="command")
    for command, text in _HELP.items():
        subparser = commands.add_parser(command, help=text, description=text)
        subparser.set_defaults(command=command)
        # Without a default, so that it does not undo a -v before the command.
        _add_verbose(subparser, default=argparse.SUPPRESS)
        if command in (Command.STATUS, Command.APPLY):
            subparser.add_argument(
                "steps",
                nargs="*",
                type=_step,
                metavar="step",
                help="run only these steps (default: all you chose in the setup)",
            )
    values = parser.parse_args(argv)
    named: list[Step] = values.steps
    # Always in the order of STEPS, because later steps rely on earlier ones.
    steps = tuple(step for step in STEPS if step in named)
    return Arguments(values.command, steps, values.verbose)


def _add_verbose(parser: argparse.ArgumentParser, *, default: bool | str) -> None:
    """Accept ``-v``."""
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        default=default,
        help="show every command that runs, and how long it takes",
    )


def _step(name: str) -> Step:
    """Return the step with this name."""
    if name not in _STEPS_BY_NAME:
        raise argparse.ArgumentTypeError(f"unknown step {name!r}, see ./pc list")
    return _STEPS_BY_NAME[name]
