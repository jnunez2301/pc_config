"""Tests of the downloads."""

import hashlib
from pathlib import Path

import pytest

from pc_config.apps.utils.downloads import check_sha256
from pc_config.shared.errors.model.setup_error import SetupError


def test_checksum(tmp_path: Path) -> None:
    path = tmp_path / "archive"
    path.write_bytes(b"content")
    check_sha256(path, hashlib.sha256(b"content").hexdigest())
    with pytest.raises(SetupError, match="archive does not match"):
        check_sha256(path, hashlib.sha256(b"other").hexdigest())
