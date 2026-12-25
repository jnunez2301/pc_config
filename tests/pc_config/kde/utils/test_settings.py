"""Tests of the settings."""

from pc_config.kde.model.setting import Setting
from pc_config.kde.utils.settings import ensure_setting
from pc_config.shared.setup.model.context import Context
from tests.fake_runner import FakeRunner

_SETTING = Setting("powerrc", "[AC][Display]", "Timeout", "-1")


def test_setting_is_written_once(context: Context, runner: FakeRunner) -> None:
    runner.answers = {"kreadconfig6": "600"}
    ensure_setting(context, _SETTING)
    assert runner.commands == [
        "kwriteconfig6 --file powerrc --group AC --group Display --key Timeout -- -1"
    ]
    assert context.report.changes == ["powerrc [AC][Display] Timeout: '600' -> '-1'"]
    runner.answers = {"kreadconfig6": "-1"}
    ensure_setting(context, _SETTING)
    assert len(runner.commands) == 1
