"""zsh loads with its plugins, from GitHub or from the copies."""

from pathlib import Path

import pytest

from .programs import run

_LOADED = """
print theme=$ZSH_THEME
(( $+functions[_zsh_autosuggest_start] )) && print suggestions
(( $+functions[_zsh_highlight] )) && print highlighting
"""


@pytest.mark.parametrize(
    "is_gone", [True, pytest.param(False, marks=pytest.mark.system)]
)
def test_shell(tmp_path: Path, is_gone: bool) -> None:
    """Install in an empty home, and open an interactive shell."""
    env = {"HOME": str(tmp_path), "UV_CACHE_DIR": str(Path.home() / ".cache/uv")}
    env["PATH"] = f"{Path.home()}/.local/bin:/usr/bin"
    if is_gone:
        moved = "url.https://github.com/pc-config-test-missing/.insteadOf"
        for owner in ("ohmyzsh", "zsh-users"):
            source = f"https://github.com/{owner}/"
            run("git", "config", "--global", "--add", moved, source, env=env)
    code, output = run("./pc", "apply", "shell", "dotfiles", env=env)
    assert code == 0, output
    assert ("installed the copy in machine/fallback" in output) is is_gone
    assert (tmp_path / ".oh-my-zsh/.git").exists() is not is_gone
    code, output = run("zsh", "-ic", _LOADED, env=env)
    assert output.split() == ["theme=essembeh", "suggestions", "highlighting"]
    code, output = run("./pc", "status", "shell", env=env)
    assert code == 0, output
