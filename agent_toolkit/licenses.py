"""Which file names count as a license file (shared by `vendor` and `validate`)."""

from __future__ import annotations

import re
from pathlib import Path

LICENSE_NAME = re.compile(r"(LICEN[CS]E|COPYING)([.-].*)?\Z", re.IGNORECASE)


def is_license_name(name: str) -> bool:
    return bool(LICENSE_NAME.match(name))


def license_files(folder: Path) -> list[str]:
    """Names of the license files directly in `folder`, sorted."""
    if not folder.is_dir():
        return []
    return sorted(p.name for p in folder.iterdir() if p.is_file() and is_license_name(p.name))


def first_line(data: bytes) -> str:
    """The first non-empty line of a text file, stripped, or "" when there is none."""
    for line in data.decode("utf-8", "replace").splitlines():
        if line.strip():
            return line.strip()
    return ""
