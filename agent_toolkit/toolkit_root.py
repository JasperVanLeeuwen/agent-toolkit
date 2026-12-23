"""Recognising the toolkit repository: its pyproject.toml names the project `agent-toolkit`."""

from __future__ import annotations

import tomllib
from pathlib import Path

from agent_toolkit.errors import UsageError


def load_toolkit_pyproject(root: Path) -> dict:
    path = root / "pyproject.toml"
    message = (
        f"{root} is not the agent-toolkit repository (no pyproject.toml with "
        'project.name = "agent-toolkit"). This command works on the toolkit itself; '
        "consumer repos use `install` and `check`."
    )
    if not path.is_file():
        raise UsageError(message)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise UsageError(f"{message} ({path.name}: {error})") from None
    if data.get("project", {}).get("name") != "agent-toolkit":
        raise UsageError(message)
    return data
