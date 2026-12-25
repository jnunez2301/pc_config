"""The running desktop session."""

from ...shared.setup.model.context import Context
from ..model.constant import KWIN_SERVICE, PLASMA_SERVICE


def is_on_bus(context: Context, service: str) -> bool:
    """Tell whether a service of the session is running."""
    return context.runner.succeeds("busctl", "--user", "status", service)


def in_plasma(context: Context) -> bool:
    """Tell whether this user has a Plasma session open."""
    return is_on_bus(context, PLASMA_SERVICE) and is_on_bus(context, KWIN_SERVICE)
