"""Tests of the private network settings."""

from dataclasses import replace

import pytest

from pc_config.network.network import apply_network, network_items
from pc_config.shared.setup.model.context import Context
from pc_config.shared.setup.model.local_settings import LocalSettings
from pc_config.shared.setup.model.paths import Paths
from tests.fake_runner import FakeRunner
from tests.files import write

_LOCAL = LocalSettings("10.0.0.1", ("10.0.0.2 server",))
_ACTIVE = "nmcli -t"
_VALUES = "nmcli -g"
_WIRED = "u-1:802-11-wireless:Home\nu-2:802-3-ethernet:Wired: 1"


@pytest.fixture(autouse=True)
def hosts(paths: Paths) -> None:
    write(paths.root / "etc/hosts", "127.0.0.1 localhost\n")


def test_without_private_settings(context: Context, runner: FakeRunner) -> None:
    assert network_items(context.paths) == ()
    apply_network(context)
    assert runner.commands == []


def test_new_machine(context: Context, runner: FakeRunner) -> None:
    write(context.paths.local / "ca/home.crt", "certificate")
    runner.answers = {_ACTIVE: _WIRED, _VALUES: "\nno"}
    apply_network(replace(context, local=_LOCAL))
    modify, up, tee, install, trust = runner.commands
    assert modify == (
        "sudo nmcli connection modify u-2 ipv4.dns 10.0.0.1 ipv4.ignore-auto-dns yes"
    )
    assert up == "sudo nmcli connection up u-2"
    assert tee == f"sudo tee -a {context.paths.root}/etc/hosts"
    assert runner.inputs[2] == "10.0.0.2 server\n"
    assert install.endswith("etc/pki/ca-trust/source/anchors/home.crt")
    assert trust == "sudo update-ca-trust extract"


def test_finished_machine(context: Context, runner: FakeRunner) -> None:
    paths = context.paths
    write(paths.root / "etc/hosts", "10.0.0.2\t server\n")
    write(paths.local / "ca/home.crt", "certificate")
    write(paths.root / "etc/pki/ca-trust/source/anchors/home.crt", "certificate")
    runner.answers = {_ACTIVE: _WIRED, _VALUES: "10.0.0.1\nyes"}
    apply_network(replace(context, local=_LOCAL))
    assert runner.commands == []


def test_wireless_only(context: Context, runner: FakeRunner) -> None:
    runner.answers = {_ACTIVE: "u-1:802-11-wireless:Home"}
    apply_network(replace(context, local=LocalSettings("10.0.0.1")))
    assert runner.commands == []


def test_everything_can_be_left_out(context: Context, runner: FakeRunner) -> None:
    text = 'dns_server = "10.0.0.1"\nhosts = ["10.0.0.2 server"]'
    write(context.paths.local / "local.toml", text)
    write(context.paths.local / "ca/home.crt")
    keys = [item.key for item in network_items(context.paths)]
    assert keys == ["dns", "host:10.0.0.2 server", "ca:home.crt"]
    apply_network(replace(context, local=_LOCAL, left_out=frozenset(keys)))
    assert runner.commands == []
