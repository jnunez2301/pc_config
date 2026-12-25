"""One part of the setup."""

from collections.abc import Callable
from dataclasses import dataclass

from .context import Context
from .item import Item
from .paths import Paths


def no_items(_: Paths) -> tuple[Item, ...]:
    """Return the items of a step that is taken or left as a whole."""
    return ()


@dataclass(frozen=True)
class Step:
    """A named part of the setup that can run on its own.

    Attributes:
        name: What the user types.
        description: One line for lists.
        apply: Makes this machine match the repository.
        items: Lists what the user can leave out.
    """

    name: str
    description: str
    apply: Callable[[Context], None]
    items: Callable[[Paths], tuple[Item, ...]] = no_items
