"""Reading of the private settings."""

import tomllib

from ...errors.model.setup_error import SetupError
from ..model.constant import LOCAL_SETTINGS
from ..model.local_settings import LocalSettings
from ..model.paths import Paths


def read_local_settings(paths: Paths) -> LocalSettings:
    """Read ``machine/local/local.toml``, or return empty settings without it."""
    path = paths.local / LOCAL_SETTINGS
    if not path.exists():
        return LocalSettings()
    try:
        values = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise SetupError(f"{path}: {error}") from error
    dns_server = values.get("dns_server", "")
    hosts = values.get("hosts", [])
    if not isinstance(dns_server, str):
        raise SetupError(f"{path}: dns_server must be text")
    if not isinstance(hosts, list) or not all(isinstance(h, str) for h in hosts):
        raise SetupError(f"{path}: hosts must be a list of texts")
    return LocalSettings(dns_server, tuple(" ".join(host.split()) for host in hosts))
