"""Copying of live edits back into the repository."""

import os

from ...shared.files.model.constant import HOME_MARKER, TEMPLATE_SUFFIX
from ...shared.files.utils.managed_file import files_in, live_path, same_content
from ...shared.setup.model.context import Context
from .managed_trees import file_key, managed_trees


def capture_dotfiles(context: Context) -> None:
    """Update the tracked files that were edited in the home folder."""
    for tree in managed_trees(context.paths):
        for source in files_in(tree):
            live = live_path(context, source, tree)
            if not live.is_file() or not context.wants(file_key(source, tree)):
                continue
            content = live.read_bytes()
            if source.suffix == TEMPLATE_SUFFIX:
                content = content.replace(os.fsencode(context.paths.home), HOME_MARKER)
            if not same_content(source, content):
                source.write_bytes(content)
                shown = source.relative_to(context.paths.machine.parent)
                context.report.line(f"captured {shown}")
    context.report.line("Review with: git diff")
    context.report.line(
        "KDE settings are in machine/config/kde/, compare: ./pc status kde"
    )
