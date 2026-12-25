"""Lines of a list that belong together."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    """A block of lines and the comment above it."""

    title: str
    lines: tuple[str, ...]
