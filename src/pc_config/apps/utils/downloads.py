"""Downloads with curl, which every Fedora has."""

import hashlib
from collections.abc import Mapping
from pathlib import Path

from ...shared.errors.model.setup_error import SetupError
from ...shared.setup.model.context import Context


def download(context: Context, url: str, target: Path) -> None:
    """Download a file."""
    context.runner.run("curl", "-fL", "--progress-bar", url, "-o", str(target))


def read_url(context: Context, url: str) -> str:
    """Return the text at a URL."""
    return context.runner.output("curl", "-fsSL", url)


def run_script(
    context: Context,
    url: str,
    folder: Path,
    env: Mapping[str, str] | None = None,
) -> None:
    """Download an installer completely, then run it."""
    script = folder / "install.sh"
    download(context, url, script)
    context.runner.run("bash", str(script), env=env)


def check_sha256(path: Path, expected: str) -> None:
    """Reject a file that is not the published one."""
    with path.open("rb") as stream:
        found = hashlib.file_digest(stream, "sha256").hexdigest()
    if found != expected:
        raise SetupError(f"{path.name} does not match its published checksum")
