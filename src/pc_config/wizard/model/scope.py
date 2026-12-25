"""How much to install."""

from enum import StrEnum


class Scope(StrEnum):
    """First answer of the guided installation."""

    EVERYTHING = "Everything"
    PREVIOUS = "Same as last time"
    CUSTOM = "Let me choose"
