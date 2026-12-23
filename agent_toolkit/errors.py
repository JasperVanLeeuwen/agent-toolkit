"""Errors the CLI knows how to report.

Each carries its exit code, and the CLI prints only the message. Any other exception is
treated as a bug: traceback and exit 3.
"""


class ToolkitError(Exception):
    exit_code = 3


class UsageError(ToolkitError):
    """Bad command line: exit 2."""

    exit_code = 2


class CheckFailed(ToolkitError):
    """A check or validation found problems: exit 1."""

    exit_code = 1


class ToolkitEnvironmentError(ToolkitError):
    """The environment is not usable (git missing, fetch failed, unreadable files): exit 3.

    Not named EnvironmentError, which is a built-in alias of OSError.
    """

    exit_code = 3
