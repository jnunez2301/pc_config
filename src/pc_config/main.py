"""Entry point."""

import logging
import os
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from .arguments.utils.parser import parse_arguments
from .commands import run_command
from .shared.command.model.command_runner import CommandRunner
from .shared.errors.model.exit_code import ExitCode
from .shared.errors.model.setup_error import SetupError
from .shared.logging.utils.logging_config import configure_logging
from .shared.setup.model.paths import Paths

logger = logging.getLogger(__name__)

_MACHINE = Path(__file__).resolve().parents[2] / "machine"


def main(argv: Sequence[str] | None = None) -> int:
    """Run one command and return its exit code."""
    arguments = parse_arguments(argv)
    if os.geteuid() == 0:
        print("Run this as your user: it calls sudo when needed", file=sys.stderr)
        return ExitCode.USAGE
    home = Path.home()
    state = home / ".local/state/pc-config"
    now = f"{datetime.now():%Y%m%d-%H%M%S}"
    log_file = state / "log" / f"{now}.log"
    try:
        configure_logging(log_file, verbose=arguments.verbose)
        names = " ".join(step.name for step in arguments.steps)
        logger.info("Command: %s %s", arguments.command, names)
        paths = Paths(_MACHINE, home, state / "backup" / now)
        code = run_command(arguments, paths, CommandRunner())
        logger.info("Exit code: %s", code)
    except (SetupError, OSError) as error:
        logger.exception("Stopped")
        print(f"Error: {error}", file=sys.stderr)
        code = ExitCode.FAILED
    except KeyboardInterrupt:
        logger.warning("Interrupted")
        print("\nInterrupted", file=sys.stderr)
        code = ExitCode.INTERRUPTED
    except Exception:
        logger.exception("Unexpected error")
        raise
    if code is ExitCode.FAILED and log_file.exists():
        print(f"Details: {log_file}", file=sys.stderr)
    return code
