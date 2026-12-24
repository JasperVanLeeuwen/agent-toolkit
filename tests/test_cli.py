import subprocess
import sys
import tomllib
import unittest

from agent_toolkit.cli import Command, run
from agent_toolkit.errors import CheckFailed, ToolkitEnvironmentError, UsageError
from tests.helpers import LAUNCHER, REPO_ROOT, CapturedIo, find_python

VERSION = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def raising(error):
    def run_command(ctx):
        raise error

    return {"boom": Command("Raise an error.", run_command)}


class HelpAndVersion(unittest.TestCase):
    def test_help_lists_commands_and_exits_0(self):
        io = CapturedIo()
        self.assertEqual(run(["--help"], io), 0)
        self.assertIn("Usage: agent-toolkit <command>", io.out())
        self.assertRegex(io.out(), r"(?m)^\s+help\s+\S")

    def test_help_command_matches_flag(self):
        a, b = CapturedIo(), CapturedIo()
        run(["help"], a)
        run(["--help"], b)
        self.assertEqual(a.out(), b.out())

    def test_command_help_works_without_required_arguments(self):
        for argv in (["vendor", "add", "--help"], ["vendor", "update", "-h"], ["upgrade", "--help"],
                     ["init", "--help"], ["install", "--help"]):
            with self.subTest(argv=argv):
                io = CapturedIo()
                self.assertEqual(run(argv, io), 0, io.err())
                self.assertIn("usage: agent-toolkit", io.out())
                self.assertEqual(io.err(), "")
    def test_version_prints_pyproject_version(self):
        io = CapturedIo()
        self.assertEqual(run(["--version"], io), 0)
        self.assertEqual(io.out().strip(), VERSION)


class UsageErrors(unittest.TestCase):
    def test_no_command_prints_usage_to_stderr_and_exits_2(self):
        io = CapturedIo()
        self.assertEqual(run([], io), 2)
        self.assertIn("Usage: agent-toolkit <command>", io.err())
        self.assertEqual(io.out(), "")

    def test_unknown_command(self):
        io = CapturedIo()
        self.assertEqual(run(["frobnicate"], io), 2)
        self.assertIn('unknown command "frobnicate"', io.err())
        self.assertIn("--help", io.err())

    HINT = "Run `agent-toolkit --help` for usage."

    def test_usage_error_gets_the_help_pointer(self):
        io = CapturedIo()
        self.assertEqual(run(["boom"], io, commands=raising(UsageError("bad flag"))), 2)
        self.assertIn(self.HINT, io.err())

    def test_usage_error_without_help_hint_has_no_pointer(self):
        io = CapturedIo()
        error = UsageError("pick --this or --that", help_hint=False)
        self.assertEqual(run(["boom"], io, commands=raising(error)), 2)
        self.assertIn("pick --this or --that", io.err())
        self.assertNotIn(self.HINT, io.err())


class ExitCodes(unittest.TestCase):
    def test_typed_errors_map_to_exit_codes_without_traceback(self):
        cases = [
            (UsageError("bad flag"), 2),
            (CheckFailed("drift found"), 1),
            (ToolkitEnvironmentError("git not found"), 3),
        ]
        for error, expected in cases:
            with self.subTest(error=error):
                io = CapturedIo()
                self.assertEqual(run(["boom"], io, commands=raising(error)), expected)
                self.assertIn(str(error), io.err())
                self.assertNotIn("Traceback", io.err())

    def test_unexpected_error_prints_traceback_and_exits_3(self):
        io = CapturedIo()
        self.assertEqual(run(["boom"], io, commands=raising(TypeError("oops"))), 3)
        self.assertIn("oops", io.err())
        self.assertIn("Traceback", io.err())

    def test_command_gets_remaining_argv_and_io(self):
        seen = {}

        def record(ctx):
            seen["ctx"] = ctx
            return 0

        io = CapturedIo(cwd="/some/where")
        run(["echo", "--flag", "value"], io, commands={"echo": Command("Echo.", record)})
        self.assertEqual(seen["ctx"].argv, ["--flag", "value"])
        self.assertEqual(seen["ctx"].cwd, io.cwd)

    def test_command_returning_none_means_0(self):
        io = CapturedIo()
        self.assertEqual(run(["x"], io, commands={"x": Command("X.", lambda ctx: None)}), 0)


class Launcher(unittest.TestCase):
    def test_runs_on_current_python(self):
        result = subprocess.run(
            [sys.executable, str(LAUNCHER), "--version"], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), VERSION)

    def test_module_entry_point(self):
        result = subprocess.run(
            [sys.executable, "-m", "agent_toolkit", "--version"],
            capture_output=True, text=True, cwd=REPO_ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), VERSION)

    def test_refuses_python_3_10_with_a_clear_message(self):
        python310 = find_python("3.10")
        if python310 is None:
            self.skipTest("Python 3.10 is not installed")
        result = subprocess.run([*python310, str(LAUNCHER), "--version"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 3)
        self.assertRegex(result.stderr.strip(), r"^agent-toolkit needs Python 3\.11 or later; this is 3\.10\.\d+$")
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
