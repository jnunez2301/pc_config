"""Names and formats of the log."""

APPLICATION_LOGGER = "pc_config"
CONSOLE_FORMAT = "[%(levelname)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
FILE_FORMAT = "%(asctime)s.%(msecs)03d [%(levelname)s] %(message)s"
KEPT_LOGS = 20
LONGEST_COMMAND = 1000
# What this logger receives is already on the terminal.
REPORT_LOGGER = "pc_config.shared.report"
