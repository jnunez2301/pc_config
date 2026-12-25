"""Tests of the private settings."""

import pytest

from pc_config.shared.errors.model.setup_error import SetupError
from pc_config.shared.setup.model.local_settings import LocalSettings
from pc_config.shared.setup.model.paths import Paths
from pc_config.shared.setup.utils.local_settings import read_local_settings
from tests.files import write


def test_without_file_there_are_no_settings(paths: Paths) -> None:
    assert read_local_settings(paths) == LocalSettings()


def test_values_are_read_and_spaces_normalized(paths: Paths) -> None:
    text = 'dns_server = "10.0.0.1"\nhosts = ["10.0.0.2 \\t server"]'
    write(paths.local / "local.toml", text)
    assert read_local_settings(paths) == LocalSettings("10.0.0.1", ("10.0.0.2 server",))


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("dns_server =", "Invalid value"),
        ("dns_server = 1", "dns_server must be text"),
        ('hosts = "one"', "hosts must be a list"),
        ("hosts = [1]", "hosts must be a list"),
    ],
)
def test_mistakes_are_explained(paths: Paths, text: str, message: str) -> None:
    write(paths.local / "local.toml", text)
    with pytest.raises(SetupError, match=message):
        read_local_settings(paths)
