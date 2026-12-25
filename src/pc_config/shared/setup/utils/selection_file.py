"""Choices of the guided installation, remembered for this machine."""

import json
import logging

from ...errors.model.setup_error import SetupError
from ..model.constant import SELECTION_FILE
from ..model.paths import Paths
from ..model.selection import Selection

logger = logging.getLogger(__name__)


def read_selection(paths: Paths) -> Selection:
    """Read what was left out before. Without the file, nothing is."""
    path = paths.config / SELECTION_FILE
    if not path.exists():
        return Selection()
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        return Selection(
            frozenset(saved["steps"]),
            {step: frozenset(keys) for step, keys in saved["items"].items()},
        )
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise SetupError(f"{path} is damaged: fix or delete it") from error


def write_selection(paths: Paths, selection: Selection) -> None:
    """Remember what was left out."""
    path = paths.config / SELECTION_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    items = {step: sorted(keys) for step, keys in selection.items.items() if keys}
    saved = {"steps": sorted(selection.steps), "items": items}
    path.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
    logger.info("Saved what was left out: %s", saved)
