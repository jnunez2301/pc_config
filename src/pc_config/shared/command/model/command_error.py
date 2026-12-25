"""The failure of another program."""

from ...errors.model.setup_error import SetupError


class CommandError(SetupError):
    """A program that is missing or that ended with an error."""
