"""Private settings of this user."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LocalSettings:
    """Values of ``machine/local/local.toml``.

    Attributes:
        dns_server: DNS server for the wired connection. Empty leaves DNS alone.
        hosts: Lines for ``/etc/hosts``.
    """

    dns_server: str = ""
    hosts: tuple[str, ...] = ()
