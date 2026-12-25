"""Where a run reads and writes."""

from dataclasses import dataclass
from pathlib import Path

from .constant import LOCAL_FOLDER


@dataclass(frozen=True)
class Paths:
    """Folders of one run.

    Attributes:
        machine: The ``machine/`` folder of this repository.
        home: Home folder of the user.
        backup: Where this run keeps the files it replaces.
        root: File system root. Tests use a temporary folder.
    """

    machine: Path
    home: Path
    backup: Path
    root: Path = Path("/")

    @property
    def local(self) -> Path:
        """Private files, which git ignores."""
        return self.machine / LOCAL_FOLDER

    @property
    def config(self) -> Path:
        """KDE and application settings of the user."""
        return self.home / ".config"

    def shown(self, path: Path) -> str:
        """Shorten a path inside the home folder."""
        if path.is_relative_to(self.home):
            return f"~/{path.relative_to(self.home)}"
        return str(path)
