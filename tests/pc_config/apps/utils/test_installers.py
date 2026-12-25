"""Tests of each installer."""

import hashlib
import json
from collections.abc import Callable
from pathlib import Path

import pytest

from pc_config.apps.utils.installers import (
    install_act,
    install_anki,
    install_bun,
    install_claude,
    install_ollama,
    install_pycharm,
)
from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner


@pytest.mark.parametrize(
    ("install", "url"),
    [
        (install_claude, "https://claude.ai/install.sh"),
        (install_bun, "https://bun.sh/install"),
        (install_ollama, "https://ollama.com/install.sh"),
    ],
)
def test_scripts_are_downloaded_before_they_run(
    context: Context,
    runner: FakeRunner,
    tmp_path: Path,
    install: Callable[[Context, Path], None],
    url: str,
) -> None:
    install(context, tmp_path)
    script = tmp_path / "install.sh"
    assert runner.commands == [
        f"curl -fL --progress-bar {url} -o {script}",
        f"bash {script}",
    ]


def test_act(context: Context, runner: FakeRunner, tmp_path: Path) -> None:
    install_act(context, tmp_path)
    programs = context.paths.home / ".local/bin"
    assert programs.is_dir()
    assert runner.commands[-1] == f"tar -xzf {tmp_path}/act.tar.gz -C {programs} act"


def test_anki(context: Context, runner: FakeRunner, tmp_path: Path) -> None:
    assets = [
        {"name": "anki-mac.dmg", "browser_download_url": "https://example.com/mac"},
        {
            "name": "anki-linux-x86_64.tar.zst",
            "browser_download_url": "https://example.com/linux",
        },
    ]
    runner.answers = {"curl": json.dumps({"assets": assets})}
    install_anki(context, tmp_path)
    download, _, install, entry = runner.commands
    assert "https://example.com/linux" in download
    assert install == "bash ./install.sh"
    prefix = context.paths.home / ".local"
    assert runner.environments[2] == {"PREFIX": str(prefix)}
    assert f"--set-value={prefix}/bin/anki %f" in entry


def test_anki_without_linux_download(
    context: Context, runner: FakeRunner, tmp_path: Path
) -> None:
    runner.answers = {"curl": json.dumps({"assets": []})}
    with pytest.raises(SetupError, match="no Linux download"):
        install_anki(context, tmp_path)


def test_pycharm(context: Context, runner: FakeRunner, tmp_path: Path) -> None:
    linux = {"link": "https://example.com/p", "checksumLink": "https://example.com/s"}
    release = {"version": "2026.3", "downloads": {"linux": linux}}
    checksum = hashlib.sha256(b"archive").hexdigest()
    runner.answers = {
        "curl -fsSL https://data.services": json.dumps({"PCP": [release]}),
        "curl -fsSL https://example.com/s": f"{checksum} *pycharm.tar.gz",
    }

    def save(command: tuple[str, ...]) -> None:
        Path(command[-1]).write_bytes(b"archive")

    runner.effects = {"curl": save}
    install_pycharm(context, tmp_path)
    local = context.paths.home / ".local"
    assert (local / "opt/pycharm-2026.3").is_dir()
    assert runner.commands[-2:] == [
        f"ln -sfn {local}/opt/pycharm-2026.3 {local}/opt/pycharm",
        f"ln -sfn {local}/opt/pycharm/bin/pycharm {local}/bin/pycharm",
    ]
