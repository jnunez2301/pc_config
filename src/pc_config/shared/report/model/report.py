"""What a run found and changed."""

import logging
from collections.abc import Callable

from ...errors.model.setup_error import SetupError
from ...logging.model.constant import REPORT_LOGGER
from .constant import BOLD, CYAN, DIM, GREEN, RESET, YELLOW

logger = logging.getLogger(REPORT_LOGGER)


class Report:
    """Print each finding, and make changes unless only checking.

    Steps make every modification through :meth:`change`, so checking and applying
    share one code path and checking cannot modify anything.

    Attributes:
        check: Only report changes.
        brief: Leave out whatever needs no change.
        changes: Changes made, or pending when checking.
        notes: What the user has to do.
    """

    def __init__(self, *, check: bool, brief: bool = False) -> None:
        self.check = check
        self.brief = brief
        self._title = ""
        self.changes: list[str] = []
        self.notes: list[str] = []

    def title(self, text: str) -> None:
        """Start the section of one step."""
        logger.info("Section: %s", text)
        self._title = f"\n{BOLD}== {text}{RESET}"
        if not self.brief:
            self._print_title()

    def ok(self, text: str) -> None:
        """Report something that is already as wanted."""
        logger.debug("Already right: %s", text)
        if not self.brief:
            self.line(f"  {GREEN}ok{RESET}    {text}")

    def skip(self, text: str) -> None:
        """Report something that does not apply to this machine."""
        logger.debug("Skipped: %s", text)
        if not self.brief:
            self.line(f"  {DIM}skip  {text}{RESET}")

    def note(self, text: str) -> None:
        """Report something the user has to do, now and in the summary."""
        logger.warning("Note: %s", text)
        self.line(f"  {YELLOW}note{RESET}  {text}")
        self.notes.append(text)

    def change(
        self, text: str, action: Callable[[], None], *, optional: bool = False
    ) -> None:
        """Run ``action``, or only report it when checking.

        The failure of an optional change becomes a note, and the step goes on.
        """
        self.changes.append(text)
        logger.info("%s: %s", "Pending" if self.check else "Changing", text)
        if self.check:
            self.line(f"  {CYAN}would{RESET} {text}")
            return
        self.line(f"  {CYAN}do{RESET}    {text}")
        try:
            action()
        except (SetupError, OSError) as error:
            if not optional:
                raise
            self.note(f"failed: {text}: {error}")

    def line(self, text: str) -> None:
        """Print at once, to stay in order with the output of other programs."""
        self._print_title()
        print(text, flush=True)

    def _print_title(self) -> None:
        """Print the title of the section, once and only if something follows."""
        if self._title:
            print(self._title, flush=True)
            self._title = ""
