"""Reading of the lists and tables in ``machine/``."""

import re
from pathlib import Path

from ...errors.model.setup_error import SetupError
from ..model.section import Section

# A # inside a word, such as in a URL, does not start a comment.
_COMMENT = re.compile(r"(^|\s)#.*$")


def read_sections(path: Path) -> tuple[Section, ...]:
    """Return the blocks of a file that blank lines separate.

    The title of a block is the first line of the comment right above its lines. A
    comment on its own, such as the description of the file, is not a block.
    """
    sections = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8")):
        cleaned = (_COMMENT.sub("", line).strip() for line in block.splitlines())
        lines = tuple(line for line in cleaned if line)
        if lines:
            first = block.strip().splitlines()[0]
            title = first.lstrip("# ") if first.startswith("#") else ""
            sections.append(Section(title, lines))
    return tuple(sections)


def read_list(path: Path) -> tuple[str, ...]:
    """Return the lines of a file without comments and blank lines."""
    return tuple(line for section in read_sections(path) for line in section.lines)


def split_row(line: str, columns: int) -> tuple[str, ...]:
    """Split an ``a | b | c`` line."""
    row = tuple(field.strip() for field in line.split("|"))
    if len(row) != columns:
        raise SetupError(f"expected {columns} columns in: {line}")
    return row


def read_table(path: Path, columns: int) -> tuple[tuple[str, ...], ...]:
    """Return the ``a | b | c`` rows of a file."""
    return tuple(split_row(line, columns) for line in read_list(path))
