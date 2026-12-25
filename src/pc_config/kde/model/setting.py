"""One value of a KDE configuration file."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Setting:
    """A value and where it is stored.

    Attributes:
        file: File name in ``~/.config``.
        group: Group as the file shows it, such as ``[AC][Display]`` or ``Layout``.
        key: Name of the value.
        value: The value.
    """

    file: str
    group: str
    key: str
    value: str

    @property
    def location(self) -> tuple[str, ...]:
        """Arguments of ``kreadconfig6`` and ``kwriteconfig6`` for this value."""
        groups = self.group.removeprefix("[").removesuffix("]").split("][")
        options = [option for name in groups for option in ("--group", name)]
        return ("--file", self.file, *options, "--key", self.key)
