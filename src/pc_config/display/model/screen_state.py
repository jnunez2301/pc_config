"""The part of the answer of ``kscreen-doctor -j`` that is used."""

from typing import TypedDict


class ScreenMode(TypedDict):
    """A mode that a monitor supports."""

    id: str
    name: str


class ScreenPosition(TypedDict):
    """Place of a monitor in the desktop."""

    x: int
    y: int


class ScreenOutput(TypedDict):
    """A connector and its monitor."""

    name: str
    connected: bool
    currentModeId: str
    modes: list[ScreenMode]
    pos: ScreenPosition
    priority: int


class ScreenState(TypedDict):
    """Every connector."""

    outputs: list[ScreenOutput]
