"""argparse for commands: errors become UsageError, help goes to the command's stdout."""

from __future__ import annotations

import argparse

from agent_toolkit.errors import UsageError


class ArgumentParser(argparse.ArgumentParser):
    def __init__(self, prog: str, description: str):
        super().__init__(prog=prog, description=description, add_help=False)
        self.add_argument("-h", "--help", action="store_true", help="Show this help.")

    def error(self, message):  # argparse calls this for bad arguments; never exit the process
        raise UsageError(f"{self.prog}: {message}")


def parse(parser: ArgumentParser, ctx):
    """Parses ctx.argv. Returns None after printing help, so the command returns 0."""
    options = ctx.argv[: ctx.argv.index("--")] if "--" in ctx.argv else ctx.argv
    if "-h" in options or "--help" in options:  # before parsing, so missing required arguments don't hide help
        ctx.stdout.write(parser.format_help())
        return None
    args = parser.parse_args(ctx.argv)
    if args.help:
        ctx.stdout.write(parser.format_help())
        return None
    return args
