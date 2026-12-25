"""What every step receives."""

from dataclasses import dataclass

from ...command.model.command_runner import CommandRunner
from ...report.model.report import Report
from .local_settings import LocalSettings
from .paths import Paths


@dataclass(frozen=True)
class Context:
    """Everything a step needs from the outside.

    Attributes:
        paths: Where to read and write.
        runner: Starts other programs.
        report: Prints findings and makes changes.
        local: Private settings.
        left_out: Keys of the items the user left out of the running step.
    """

    paths: Paths
    runner: CommandRunner
    report: Report
    local: LocalSettings
    left_out: frozenset[str] = frozenset()

    def wants(self, key: str) -> bool:
        """Tell whether the user kept an item of the running step."""
        return key not in self.left_out
