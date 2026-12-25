"""Tests of copying edits back."""

from dataclasses import replace

from pc_config.dotfiles.utils.capture import capture_dotfiles
from pc_config.shared.setup.model.context import Context
from tests.files import write


def test_edits_return_to_the_repository(context: Context) -> None:
    machine, home = context.paths.machine, context.paths.home
    template = write(machine / "home/.zshrc.tmpl", "cd @HOME@")
    same = write(machine / "home/same", "same")
    absent = write(machine / "home/absent", "absent")
    left_out = write(machine / "home/left-out", "old")
    private = write(machine / "local/home/.gitconfig", "old")
    write(home / ".zshrc", f"cd {home}/work")
    write(home / "same", "same")
    write(home / "left-out", "new")
    write(home / ".gitconfig", "new")
    capture_dotfiles(replace(context, left_out=frozenset({"left-out"})))
    assert template.read_text() == "cd @HOME@/work"
    assert same.read_text() == "same"
    assert absent.read_text() == "absent"
    assert left_out.read_text() == "old"
    assert private.read_text() == "new"
