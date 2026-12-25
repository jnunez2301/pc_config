"""An application with its own installer."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ...shared.setup.model.context import Context


@dataclass(frozen=True)
class App:
    """How to recognize and install an application.

    Attributes:
        name: Key and short name.
        label: Name for people.
        installed: Path that exists once installed, from the home folder or absolute.
        install: Installs it, using a temporary folder.
    """

    name: str
    label: str
    installed: str
    install: Callable[[Context, Path], None]
