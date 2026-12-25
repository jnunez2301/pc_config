"""Tests of the files that come from the repository."""

from pc_config.shared.files.utils.managed_file import ensure_file, ensure_root_file
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner
from tests.files import write


def test_template_gets_the_home_folder(context: Context) -> None:
    source = write(context.paths.machine / "app.desktop.tmpl", "Exec=@HOME@/app")
    target = context.paths.home / "menu/app.desktop"
    ensure_file(context, source, target)
    assert target.read_text() == f"Exec={context.paths.home}/app"
    assert not context.paths.backup.exists()


def test_replaced_file_is_backed_up_once(context: Context) -> None:
    source = write(context.paths.machine / "file", "new")
    target = write(context.paths.home / "file", "old")
    ensure_file(context, source, target)
    ensure_file(context, source, target)
    assert target.read_text() == "new"
    assert context.report.changes == ["write ~/file"]
    copy = context.paths.backup / target.relative_to("/")
    assert copy.read_text() == "old"


def test_checking_leaves_the_file(checking: Context) -> None:
    source = write(checking.paths.machine / "file", "new")
    target = checking.paths.home / "file"
    ensure_file(checking, source, target)
    assert not target.exists()


def test_modes(context: Context) -> None:
    script = write(context.paths.machine / "script", mode=0o700)
    plain = write(context.paths.machine / "plain", mode=0o600)
    home = context.paths.home
    ensure_file(context, script, home / "script")
    ensure_file(context, plain, home / "plain")
    ensure_file(context, plain, home / ".ssh/config")
    modes = {
        name: (home / name).stat().st_mode & 0o777
        for name in ("script", "plain", ".ssh/config", ".ssh")
    }
    assert modes == {
        "script": 0o755,
        "plain": 0o644,
        ".ssh/config": 0o600,
        ".ssh": 0o700,
    }


def test_system_file_is_installed_as_root(context: Context, runner: FakeRunner) -> None:
    source = write(context.paths.machine / "a.repo", "new")
    target = context.paths.root / "a.repo"
    assert ensure_root_file(context, source, target)
    assert runner.commands == [
        f"sudo install -D -m 644 -o root -g root {source} {target}"
    ]
    write(target, "new")
    assert not ensure_root_file(context, source, target)
