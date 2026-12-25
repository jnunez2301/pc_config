"""Values of the KDE configuration files."""

from ...shared.setup.model.context import Context
from ..model.constant import UNSET
from ..model.setting import Setting


def read_setting(context: Context, setting: Setting, default: str = "") -> str:
    """Return the current value, counting the defaults of the system."""
    return context.runner.output(
        "kreadconfig6", *setting.location, "--default", default
    )


def write_setting(context: Context, setting: Setting) -> None:
    """Store a value."""
    # "--" because a value such as -1 looks like an option.
    context.runner.run("kwriteconfig6", *setting.location, "--", setting.value)


def ensure_setting(context: Context, setting: Setting) -> None:
    """Make one value match the repository."""
    name = f"{setting.file} {setting.group} {setting.key}"
    current = read_setting(context, setting, UNSET)
    if current == setting.value:
        context.report.ok(name)
        return
    context.report.change(
        f"{name}: {current!r} -> {setting.value!r}",
        lambda: write_setting(context, setting),
    )
