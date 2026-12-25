"""Exit codes of the command."""

from enum import IntEnum


class ExitCode(IntEnum):
    """Stable exit codes that a calling program can rely on."""

    OK = 0
    FAILED = 1
    USAGE = 2
    PENDING = 3
    INTERRUPTED = 130
