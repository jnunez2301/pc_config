"""One thing the user can leave out of a step."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    """A selectable part of a step.

    Attributes:
        key: Stable name, saved when the user leaves the item out.
        label: What the guided installation shows.
        group: Heading above related items.
    """

    key: str
    label: str
    group: str = ""
