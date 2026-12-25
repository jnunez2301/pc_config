"""The part of the answer of ``pactl`` that is used."""

from typing import TypedDict


class SoundCard(TypedDict):
    """A sound card and how it is used."""

    name: str
    active_profile: str
