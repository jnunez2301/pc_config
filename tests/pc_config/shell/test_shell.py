"""Tests of the login shell."""

import os
import pwd
from pathlib import Path

import pytest

from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from pc_config.shell.shell import apply_shell
from tests.fake_runner import FakeRunner
from tests.files import write


def _user(shell: str) -> pwd.struct_passwd:
    return pwd.struct_passwd(("me", "x", 1000, 1000, "", "/home/me", shell))


def test_new_machine(
    context: Context, runner: FakeRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pwd, "getpwuid", lambda _: _user("/bin/bash"))
    apply_shell(context)
    *clones, shell = runner.commands
    assert len(clones) == 3
    assert clones[0].endswith(f"ohmyzsh {context.paths.home}/.oh-my-zsh")
    # Without this, git asks for a password if the repository is gone.
    assert runner.environments[0] == {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": ""}
    assert context.report.notes == []
    assert shell == "sudo usermod -s /usr/bin/zsh me"


def test_finished_machine(
    context: Context, runner: FakeRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pwd, "getpwuid", lambda _: _user("/usr/bin/zsh"))
    for name in ("zsh-autosuggestions", "zsh-syntax-highlighting"):
        os.makedirs(context.paths.home / ".oh-my-zsh/custom/plugins" / name)
    apply_shell(context)
    assert runner.commands == []


def test_a_repository_that_is_gone_is_replaced_by_the_copy(
    context: Context, runner: FakeRunner
) -> None:
    def unpack(command: tuple[str, ...]) -> None:
        write(Path(command[-1]) / "origin", command[2])

    runner.failing = {"git clone"}
    runner.effects = {"tar": unpack}
    apply_shell(context)
    home, fallback = context.paths.home, context.paths.machine / "fallback"
    origin = home / ".oh-my-zsh/origin"
    assert origin.read_text() == str(fallback / "ohmyzsh.tar.gz")
    plugins = home / ".oh-my-zsh/custom/plugins"
    assert sorted(path.name for path in plugins.iterdir()) == [
        "zsh-autosuggestions",
        "zsh-syntax-highlighting",
    ]
    assert len(context.report.notes) == 3
    assert "delete ~/.oh-my-zsh" in context.report.notes[0]


def test_a_damaged_copy_leaves_nothing_behind(
    context: Context, runner: FakeRunner
) -> None:
    runner.failing = {"git clone", "tar"}
    with pytest.raises(SetupError, match="tar failed"):
        apply_shell(context)
    assert list(context.paths.home.iterdir()) == []
