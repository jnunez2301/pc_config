"""A command runner that starts nothing."""

from collections.abc import Callable, Mapping
from pathlib import Path

from pc_config.shared.command.model.command_error import CommandError
from pc_config.shared.command.model.command_runner import CommandRunner


class FakeRunner(CommandRunner):
    """Answer from a table and record what would run.

    Attributes:
        answers: Output by the start of the command. Other commands fail.
        programs: Programs that exist.
        failing: Starts of the commands that fail when run.
        effects: What running a command does, by the start of the command.
        commands: Commands that ran, in order.
        environments: Extra variables of each command that ran.
        inputs: Text passed to each command that ran.
    """

    def __init__(self) -> None:
        self.answers: dict[str, str] = {}
        self.programs: set[str] = set()
        self.failing: set[str] = set()
        self.effects: dict[str, Callable[[tuple[str, ...]], None]] = {}
        self.commands: list[str] = []
        self.environments: list[Mapping[str, str] | None] = []
        self.inputs: list[str | None] = []

    def run(
        self,
        *command: str,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
    ) -> None:
        """Record the command."""
        line = " ".join(command)
        self.commands.append(line)
        self.environments.append(env)
        self.inputs.append(stdin)
        if any(line.startswith(start) for start in self.failing):
            raise CommandError(f"{command[0]} failed")
        for start, effect in self.effects.items():
            if line.startswith(start):
                effect(command)

    def output(self, *command: str) -> str:
        """Return the answer with the longest matching start."""
        line = " ".join(command)
        matches = [start for start in self.answers if line.startswith(start)]
        if not matches:
            raise CommandError(f"no answer for: {line}")
        return self.answers[max(matches, key=len)]

    def exists(self, program: str) -> bool:
        """Tell whether the test declared the program."""
        return program in self.programs
