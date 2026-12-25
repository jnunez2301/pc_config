"""Installation of each application, always in its latest version."""

import json
from pathlib import Path

from ...shared.errors.model.setup_error import SetupError
from ...shared.setup.model.context import Context
from ..model.constant import (
    ACT_URL,
    ANKI_ASSET,
    ANKI_RELEASE_URL,
    BUN_URL,
    CLAUDE_URL,
    OLLAMA_URL,
    PYCHARM_RELEASE_URL,
)
from ..model.github_release import GithubRelease
from ..model.jetbrains_release import PycharmReleases
from .downloads import check_sha256, download, read_url, run_script


def install_claude(context: Context, folder: Path) -> None:
    """Install Claude Code."""
    run_script(context, CLAUDE_URL, folder)


def install_bun(context: Context, folder: Path) -> None:
    """Install bun."""
    run_script(context, BUN_URL, folder)


def install_ollama(context: Context, folder: Path) -> None:
    """Install Ollama and its service."""
    run_script(context, OLLAMA_URL, folder)


def install_act(context: Context, folder: Path) -> None:
    """Install act, which runs GitHub workflows locally."""
    archive = folder / "act.tar.gz"
    download(context, ACT_URL, archive)
    programs = context.paths.home / ".local/bin"
    programs.mkdir(parents=True, exist_ok=True)
    context.runner.run("tar", "-xzf", str(archive), "-C", str(programs), "act")


def install_anki(context: Context, folder: Path) -> None:
    """Install Anki for this user only."""
    release: GithubRelease = json.loads(read_url(context, ANKI_RELEASE_URL))
    links = [
        asset["browser_download_url"]
        for asset in release["assets"]
        if asset["name"].endswith(ANKI_ASSET)
    ]
    if not links:
        raise SetupError("the latest Anki release has no Linux download")
    archive = folder / "anki.tar.zst"
    download(context, links[0], archive)
    context.runner.run(
        *("tar", "--zstd", "-xf", str(archive)),
        *("-C", str(folder), "--strip-components=1"),
    )
    prefix = context.paths.home / ".local"
    context.runner.run("bash", "./install.sh", cwd=folder, env={"PREFIX": str(prefix)})
    # The desktop session does not have ~/.local/bin in its PATH, so the menu entry
    # disappears unless it uses the full path.
    program = prefix / "bin/anki"
    context.runner.run(
        "desktop-file-edit",
        *("--set-key=Exec", f"--set-value={program} %f"),
        *("--set-key=TryExec", f"--set-value={program}"),
        str(prefix / "share/applications/anki.desktop"),
    )


def install_pycharm(context: Context, folder: Path) -> None:
    """Install PyCharm for this user only."""
    releases: PycharmReleases = json.loads(read_url(context, PYCHARM_RELEASE_URL))
    release = releases["PCP"][0]
    source = release["downloads"]["linux"]
    archive = folder / "pycharm.tar.gz"
    download(context, source["link"], archive)
    check_sha256(archive, read_url(context, source["checksumLink"]).split()[0])
    local = context.paths.home / ".local"
    versioned = local / "opt" / f"pycharm-{release['version']}"
    versioned.mkdir(parents=True, exist_ok=True)
    context.runner.run(
        *("tar", "-xzf", str(archive)),
        *("-C", str(versioned), "--strip-components=1"),
    )
    current = local / "opt/pycharm"
    program = local / "bin/pycharm"
    program.parent.mkdir(parents=True, exist_ok=True)
    context.runner.run("ln", "-sfn", str(versioned), str(current))
    context.runner.run("ln", "-sfn", str(current / "bin/pycharm"), str(program))
