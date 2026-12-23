"""Shared test helpers."""

import io
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = REPO_ROOT / "agent-toolkit.py"


class CapturedIo:
    """Stands in for the real streams when a test runs a command in-process."""

    def __init__(self, cwd=None, env=None):
        self.cwd = Path(cwd) if cwd is not None else Path.cwd()
        self.env = dict(env or {})
        self.stdout = io.StringIO()
        self.stderr = io.StringIO()

    def out(self):
        return self.stdout.getvalue()

    def err(self):
        return self.stderr.getvalue()


def find_python(version):
    """Returns a command list that runs Python `version` (like "3.10"), or None."""
    if sys.platform == "win32" and shutil.which("py"):
        probe = subprocess.run(["py", f"-{version}", "-c", "pass"], capture_output=True)
        if probe.returncode == 0:
            return ["py", f"-{version}"]
    exe = shutil.which(f"python{version}")
    return [exe] if exe else None
