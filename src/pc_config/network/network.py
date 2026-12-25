"""Private DNS server, host names and certificate authorities."""

from pathlib import Path

from ..shared.files.utils.managed_file import ensure_root_file, files_in
from ..shared.setup.model.context import Context
from ..shared.setup.model.item import Item
from ..shared.setup.model.paths import Paths
from ..shared.setup.utils.local_settings import read_local_settings
from .model.constant import CERTIFICATE_FOLDER, WIRED


def network_items(paths: Paths) -> tuple[Item, ...]:
    """List the private network settings that exist."""
    local = read_local_settings(paths)
    dns = [Item("dns", f"DNS server {local.dns_server}")] if local.dns_server else []
    return (
        *dns,
        *(Item(f"host:{line}", f"Host {line}") for line in local.hosts),
        *(Item(f"ca:{c.name}", f"Certificate {c.name}") for c in _certificates(paths)),
    )


def apply_network(context: Context) -> None:
    """Apply the private network settings."""
    if not context.local.dns_server:
        context.report.skip("DNS (not set in machine/local/local.toml)")
    elif context.wants("dns"):
        _ensure_dns(context, context.local.dns_server)
    hosts = (context.paths.root / "etc/hosts").read_text(encoding="utf-8")
    known = {" ".join(line.split()) for line in hosts.splitlines()}
    for line in context.local.hosts:
        if context.wants(f"host:{line}"):
            _ensure_host(context, line, known)
    for certificate in _certificates(context.paths):
        if context.wants(f"ca:{certificate.name}"):
            _ensure_certificate(context, certificate)


def _certificates(paths: Paths) -> list[Path]:
    """Return the private certificate authorities."""
    return files_in(paths.local / "ca")


def _ensure_dns(context: Context, server: str) -> None:
    """Use only this DNS server on the wired connection."""
    active = context.runner.output(
        *("nmcli", "-t", "-f", "UUID,TYPE,NAME", "connection", "show", "--active")
    )
    connections = [line.split(":", 2) for line in active.splitlines()]
    wired = [(uuid, name) for uuid, kind, name in connections if kind == WIRED]
    if not wired:
        context.report.skip("DNS (no active wired connection)")
        return
    uuid, name = wired[0]
    fields = "ipv4.dns,ipv4.ignore-auto-dns"
    current = context.runner.output("nmcli", "-g", fields, "connection", "show", uuid)
    if current.split() == [server, "yes"]:
        context.report.ok(f"DNS on {name}")
        return

    def use_server() -> None:
        nmcli = ("sudo", "nmcli", "connection")
        values = ("ipv4.dns", server, "ipv4.ignore-auto-dns", "yes")
        context.runner.run(*nmcli, "modify", uuid, *values)
        context.runner.run(*nmcli, "up", uuid)

    context.report.change(f"use {server} as DNS on {name}", use_server)


def _ensure_host(context: Context, line: str, known: set[str]) -> None:
    """Add a line to the hosts file."""
    if line in known:
        context.report.ok(f"hosts: {line}")
        return
    path = str(context.paths.root / "etc/hosts")
    context.report.change(
        f"hosts: add {line}",
        lambda: context.runner.run("sudo", "tee", "-a", path, stdin=f"{line}\n"),
    )


def _ensure_certificate(context: Context, certificate: Path) -> None:
    """Trust a certificate authority."""
    target = context.paths.root / CERTIFICATE_FOLDER / certificate.name
    if ensure_root_file(context, certificate, target):
        context.report.change(
            f"trust {certificate.name}",
            lambda: context.runner.run("sudo", "update-ca-trust", "extract"),
        )
