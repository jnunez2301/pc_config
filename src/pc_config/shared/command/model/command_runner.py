"""The only place that starts other programs."""

import logging
import os
import shlex
import shutil
import subprocess
import time
from collections.abc import Mapping
from pathlib import Path
from textwrap import shorten

from ...logging.model.constant import LONGEST_COMMAND
from .command_error import CommandError
from .constant import ENGLISH_OUTPUT

logger = logging.getLogger(__name__)


class CommandRunner:
    """Run programs without a shell."""

    def run(
        self,
        *command: str,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
    ) -> None:
        """Run a program that changes something, showing its output.

        Output is hidden when text is passed on standard input, because ``tee``
        would repeat it. That text and the environment are not logged.
        """
        line = _loggable(command)
        logger.info("Running: %s", line)
        started = time.monotonic()
        try:
            subprocess.run(
                command,
                check=True,
                cwd=cwd,
                env={**os.environ, **(env or {})},
                input=stdin,
                stdout=None if stdin is None else subprocess.DEVNULL,
                text=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            logger.warning("Failed after %s: %s", _elapsed(started), error)
            raise CommandError(str(error)) from error
        logger.info("Finished in %s: %s", _elapsed(started), line)

    def output(self, *command: str) -> str:
        """Return what a program that changes nothing prints."""
        line = _loggable(command)
        started = time.monotonic()
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                check=True,
                encoding="utf-8",
                env={**os.environ, **ENGLISH_OUTPUT},
            )
        except subprocess.CalledProcessError as error:
            # Often an answer instead of a problem, such as a package not installed.
            logger.debug(
                "Read with exit code %s in %s: %s %s",
                error.returncode,
                _elapsed(started),
                line,
                error.stderr.strip(),
            )
            raise CommandError(f"{error}\n{error.stderr}".strip()) from error
        except OSError as error:
            logger.debug("Could not start: %s", error)
            raise CommandError(str(error)) from error
        logger.debug("Read in %s: %s", _elapsed(started), line)
        return completed.stdout.rstrip("\n")

    def output_or_empty(self, *command: str) -> str:
        """Return what a program prints, or nothing if it fails or is missing."""
        try:
            return self.output(*command)
        except CommandError:
            return ""

    def succeeds(self, *command: str) -> bool:
        """Tell whether a program that changes nothing ends without an error."""
        try:
            self.output(*command)
        except CommandError:
            return False
        return True

    def exists(self, program: str) -> bool:
        """Tell whether a program is installed."""
        return shutil.which(program) is not None


def _loggable(command: tuple[str, ...]) -> str:
    """Write a command in one line. Some include whole scripts."""
    return shorten(shlex.join(command), LONGEST_COMMAND, placeholder=" [...]")


def _elapsed(started: float) -> str:
    """Return the time since a moment of the monotonic clock."""
    return f"{time.monotonic() - started:.2f} s"
