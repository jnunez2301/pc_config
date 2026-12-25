"""Running of programs, and waiting for them."""

import os
import subprocess
import time
from collections.abc import Callable, Mapping
from pathlib import Path

REPOSITORY = Path(__file__).parents[1]
_TIMEOUT = 60


def run(*command: str, env: Mapping[str, str] | None = None) -> tuple[int, str]:
    """Run a program in the repository, and return its exit code and output."""
    completed = subprocess.run(
        command,
        check=False,
        cwd=REPOSITORY,
        env={**os.environ, **(env or {})},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return completed.returncode, completed.stdout


def wait_for(condition: Callable[[], bool], what: str) -> None:
    """Wait until something is true."""
    deadline = time.monotonic() + _TIMEOUT
    while not condition():
        if time.monotonic() > deadline:
            raise TimeoutError(what)
        time.sleep(0.5)
