"""Command dispatch, help, version and exit codes."""

from __future__ import annotations

import os
import sys
import tomllib
import traceback
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Callable, Mapping, TextIO

from agent_toolkit import check, generate, init, install, upgrade, validate, vendor
from agent_toolkit.errors import ToolkitError, UsageError
from agent_toolkit.textfiles import printable, sentenceless

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


@dataclass(frozen=True)
class Command:
    summary: str
    run: Callable[["Context"], int | None]


@dataclass(frozen=True)
class Context:
    """What a command gets: its own arguments, the working folder, environment and streams."""

    argv: list[str]
    cwd: Path
    env: Mapping[str, str]
    stdout: TextIO
    stderr: TextIO
    commands: Mapping[str, Command]
    stdin: TextIO | None = None  # None: nobody to ask


def toolkit_version() -> str:
    if PYPROJECT.is_file():
        return tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"]
    from importlib.metadata import version  # installed with pipx/uvx: no pyproject beside us

    return version("agent-toolkit")


def _help(ctx: Context) -> int:
    ctx.stdout.write(usage(ctx.commands))
    return 0


DEFAULT_COMMANDS: dict[str, Command] = {
    "help": Command("Show this help.", _help),
    "init": Command(init.SUMMARY, init.run),
    "install": Command(install.SUMMARY, install.run),
    "upgrade": Command(upgrade.SUMMARY, upgrade.run),
    "check": Command(check.SUMMARY, check.run),
    "validate": Command(validate.SUMMARY, validate.run),
    "generate": Command(generate.SUMMARY, generate.run),
    "vendor": Command(vendor.SUMMARY, vendor.run),
}


def usage(commands: Mapping[str, Command]) -> str:
    width = max(len(name) for name in commands)
    lines = [f"  {name.ljust(width)}  {command.summary}" for name, command in commands.items()]
    return "\n".join(
        [
            "Usage: agent-toolkit <command> [options]",
            "",
            "Commands:",
            *lines,
            "",
            "Options:",
            "  --help     Show this help.",
            "  --version  Print the toolkit version.",
            "",
            "Exit codes: 0 ok, 1 check or validation failed, 2 usage error, 3 environment error.",
            "",
        ]
    )


def run(argv: list[str], io, commands: Mapping[str, Command] | None = None) -> int:
    """Runs one CLI invocation. `io` has cwd, env, stdin, stdout and stderr; returns the exit code."""
    commands = DEFAULT_COMMANDS if commands is None else commands
    if not argv:
        io.stderr.write(usage(commands))
        return 2
    first, rest = argv[0], list(argv[1:])
    if first in ("--help", "-h"):
        io.stdout.write(usage(commands))
        return 0
    try:
        if first == "--version":
            io.stdout.write(f"{toolkit_version()}\n")
            return 0
        command = commands.get(first)
        if command is None:
            raise UsageError(f'unknown command "{first}". Run `agent-toolkit --help` for the list.')
        ctx = Context(rest, Path(io.cwd), io.env, io.stdout, io.stderr, commands,
                      getattr(io, "stdin", None))
        code = command.run(ctx)
        return 0 if code is None else code
    except ToolkitError as error:
        _flush(io.stdout)  # so a command's report comes out before the failure line
        io.stderr.write(f"agent-toolkit: {printable(str(error))}\n")
        if isinstance(error, UsageError) and error.help_hint and "--help" not in str(error):
            io.stderr.write("Run `agent-toolkit --help` for usage.\n")
        return error.exit_code
    except Exception as error:  # anything else is a bug in the toolkit
        _flush(io.stdout)
        io.stderr.write("agent-toolkit: unexpected error (this is a bug):\n")
        frames = "".join(traceback.format_tb(error.__traceback__))
        io.stderr.write(f"Traceback (most recent call last):\n{frames}{_described(error)}\n")
        return 3


def _described(error: Exception) -> str:
    """The error without sentences: it can name a file or a value that a branch chose."""
    if isinstance(error, OSError) and error.strerror and error.filename is not None:
        files = " -> ".join(sentenceless(str(f)) for f in (error.filename, error.filename2) if f is not None)
        return f"{type(error).__name__}: {error.strerror}: {files}"
    return f"{type(error).__name__}: {sentenceless(str(error))}"


def _flush(stream) -> None:
    flush = getattr(stream, "flush", None)
    if flush is not None:
        flush()


def main(argv: list[str] | None = None) -> int:
    io = SimpleNamespace(cwd=Path.cwd(), env=os.environ, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)
    return run(sys.argv[1:] if argv is None else argv, io)
