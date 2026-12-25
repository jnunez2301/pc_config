"""Validated command-line arguments."""

from dataclasses import dataclass

from ...shared.setup.model.step import Step
from .command import Command


@dataclass(frozen=True)
class Arguments:
    """One command and the steps the user named, if any.

    Attributes:
        command: What to do.
        steps: Steps to run. Empty means those chosen in the setup.
        verbose: Show the log while running.
    """

    command: Command
    steps: tuple[Step, ...] = ()
    verbose: bool = False
