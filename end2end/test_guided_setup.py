"""The guided setup, driven through a real terminal."""

import json
import os
import pty
import select
import subprocess
import time
from pathlib import Path

from .programs import REPOSITORY, run

_DOWN = "\x1b[B"
_ENTER = "\r"
_TIMEOUT = 60


class Terminal:
    """A program and the keyboard that controls it."""

    def __init__(self, *command: str, env: dict[str, str]) -> None:
        self.seen = ""
        self.terminal, program_side = pty.openpty()
        self.process = subprocess.Popen(
            command,
            cwd=REPOSITORY,
            env={**os.environ, **env},
            stdin=program_side,
            stdout=program_side,
            stderr=program_side,
        )
        os.close(program_side)

    def answer(self, question: str, keys: str) -> None:
        """Wait for a question and press keys."""
        self._read_until(question)
        self.seen = ""
        os.write(self.terminal, keys.encode())

    def exit_code(self) -> int:
        """Wait for the program to end."""
        self._read_until(None)
        return self.process.wait()

    def _read_until(self, text: str | None) -> None:
        """Read until a text appears, or until the end."""
        deadline = time.monotonic() + _TIMEOUT
        while text is None or text not in self.seen:
            if time.monotonic() > deadline:
                raise TimeoutError(f"{text!r} not in {self.seen!r}")
            if not select.select([self.terminal], [], [], 0.5)[0]:
                continue
            try:
                data = os.read(self.terminal, 65536).decode(errors="replace")
            except OSError:
                # Linux reports the end of a pseudo-terminal as an error.
                if text is None:
                    return
                raise
            self.seen += data
            if "\x1b[6n" in data:
                # The program asks where the cursor is.
                os.write(self.terminal, b"\x1b[1;1R")


def test_only_the_chosen_files_are_installed(tmp_path: Path) -> None:
    """Choose one part, leave out its first file, and apply."""
    env = {
        "HOME": str(tmp_path),
        "PATH": f"{Path.home()}/.local/bin:{os.environ['PATH']}",
        "TERM": "xterm-256color",
        "UV_CACHE_DIR": str(Path.home() / ".cache/uv"),
    }
    terminal = Terminal("./pc", env=env)
    terminal.answer("What do you want to set up?", _DOWN + _ENTER)
    # "a" twice would tick everything again: once leaves nothing ticked.
    terminal.answer("Which parts?", f"a{_DOWN * 8} {_ENTER}")
    terminal.answer("Files of the home folder:", f" {_ENTER}")
    terminal.answer("Apply these changes", "y")
    assert terminal.exit_code() == 0
    (log,) = (tmp_path / ".local/state/pc-config/log").iterdir()
    assert "Changing: write ~/.zshrc" in log.read_text()

    assert (tmp_path / ".zshrc").is_file()
    assert not (tmp_path / ".config/VSCodium/User/settings.json").exists()
    saved = json.loads((tmp_path / ".config/pc-config/selection.json").read_text())
    assert "dotfiles" not in saved["steps"]
    assert "packages" in saved["steps"]
    assert saved["items"] == {"dotfiles": [".config/VSCodium/User/settings.json"]}
    code, output = run("./pc", "status", env=env)
    assert code == 0, output
