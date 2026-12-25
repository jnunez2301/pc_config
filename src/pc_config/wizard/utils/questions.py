"""Questions on the terminal. Ctrl+C raises KeyboardInterrupt."""

from collections.abc import Collection, Iterable
from itertools import groupby

import questionary

from ...shared.setup.model.item import Item
from ..model.constant import CHECKBOX_HELP
from ..model.scope import Scope


def ask_scope(scopes: Iterable[Scope]) -> Scope:
    """Ask how much to install."""
    choices = [questionary.Choice(scope.value, scope) for scope in scopes]
    return Scope(
        questionary.select("What do you want to set up?", choices).unsafe_ask()
    )


def ask_left_out(
    question: str, items: Iterable[Item], left_out: Collection[str]
) -> frozenset[str]:
    """Let the user tick items, and return the keys of those left out."""
    choices: list[questionary.Choice] = []
    keys = set()
    for group, members in groupby(items, key=lambda item: item.group):
        if group:
            choices.append(questionary.Separator(f"-- {group}"))
        for item in members:
            keys.add(item.key)
            choices.append(
                questionary.Choice(
                    item.label, item.key, checked=item.key not in left_out
                )
            )
    ticked = questionary.checkbox(
        question, choices, instruction=CHECKBOX_HELP
    ).unsafe_ask()
    return frozenset(keys.difference(ticked))


def ask_confirmation(question: str) -> bool:
    """Ask a yes or no question. Enter alone means no."""
    return bool(questionary.confirm(question, default=False).unsafe_ask())
