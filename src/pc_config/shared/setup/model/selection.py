"""What the user left out on this machine."""

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Selection:
    """Steps and items left out.

    What is left out is kept, instead of what is chosen, so that anything added to
    the repository later is included.
    """

    steps: frozenset[str] = frozenset()
    items: Mapping[str, frozenset[str]] = field(default_factory=dict)

    def left_out(self, step: str) -> frozenset[str]:
        """Return the items left out of a step."""
        return self.items.get(step, frozenset())
