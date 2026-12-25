"""One global shortcut."""

from dataclasses import dataclass

from .constant import SHORTCUT_FILE
from .setting import Setting


@dataclass(frozen=True)
class Shortcut:
    """The keys of an action.

    Attributes:
        component: Program that owns the action. ``*.desktop`` starts an application.
        action: Name of the action.
        keys: Keys such as ``Meta+Shift+R``, or ``none``.
        description: Text for people.
    """

    component: str
    action: str
    keys: str
    description: str

    @property
    def is_application(self) -> bool:
        """Tell whether it starts an application."""
        return self.component.endswith(".desktop")

    def stored_as(self, value: str) -> Setting:
        """Return the value of the shortcuts file for this action."""
        group = f"services][{self.component}" if self.is_application else self.component
        return Setting(SHORTCUT_FILE, group, self.action, value)
