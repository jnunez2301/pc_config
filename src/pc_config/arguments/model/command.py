"""What the program is asked to do."""

from enum import StrEnum


class Command(StrEnum):
    """Subcommands."""

    SETUP = "setup"
    STATUS = "status"
    APPLY = "apply"
    CAPTURE = "capture"
    LIST = "list"
