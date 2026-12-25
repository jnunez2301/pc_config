"""Wanted state of one monitor."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Monitor:
    """How a monitor is used.

    Attributes:
        output: Connector, such as ``DP-2``.
        mode: Resolution and refresh rate, such as ``1920x1080@165``.
        position: Place in the desktop, such as ``1920,0``.
        priority: ``1`` for the primary monitor.
    """

    output: str
    mode: str
    position: str
    priority: str

    @property
    def options(self) -> tuple[str, ...]:
        """Arguments of ``kscreen-doctor`` for this state."""
        prefix = f"output.{self.output}"
        return (
            f"{prefix}.enable",
            f"{prefix}.mode.{self.mode}",
            f"{prefix}.position.{self.position}",
            f"{prefix}.priority.{self.priority}",
        )
