"""Profiles of the sound cards."""

import json

from ..shared.files.utils.table import read_table
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from .model.sound_card import SoundCard

_LIST = "config/audio.conf"


def audio_items(paths: Paths) -> tuple[Item, ...]:
    """List the sound cards."""
    return tuple(
        Item(card, f"{card}: {profile}")
        for card, profile in read_table(paths.machine / _LIST, 2)
    )


def apply_audio(context: Context) -> None:
    """Set the profile of the sound cards that are connected."""
    answer = context.runner.output_or_empty("pactl", "--format=json", "list", "cards")
    if not answer:
        context.report.skip("sound cards (no audio session)")
        return
    cards: list[SoundCard] = json.loads(answer)
    for part, profile in read_table(context.paths.machine / _LIST, 2):
        if not context.wants(part):
            continue
        matches = [card for card in cards if part in card["name"]]
        if not matches:
            context.report.skip(f"{part} (not connected)")
        for card in matches:
            _ensure_profile(context, part, card, profile)


def _ensure_profile(context: Context, part: str, card: SoundCard, profile: str) -> None:
    """Set the profile of one card."""
    if card["active_profile"] == profile:
        context.report.ok(f"{part}: {profile}")
        return
    context.report.change(
        f"{part}: {card['active_profile']} -> {profile}",
        lambda: context.runner.run("pactl", "set-card-profile", card["name"], profile),
    )
