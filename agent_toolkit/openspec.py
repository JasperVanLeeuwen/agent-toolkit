"""Recognising OpenSpec-generated skills, which the toolkit never touches (ADR 0003)."""

from __future__ import annotations

from pathlib import Path

from agent_toolkit.frontmatter import FrontmatterError, parse_frontmatter


def is_openspec_skill_dir(folder: Path) -> bool:
    """True when `folder` holds an OpenSpec skill, or a SKILL.md we cannot read safely.

    OpenSpec's skills are named `openspec*` or carry `metadata.author: openspec`. A SKILL.md
    whose frontmatter does not parse also counts, so that install never overwrites or removes
    a skill it cannot identify.
    """
    if folder.name.startswith("openspec"):
        return True
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return False
    try:
        data = parse_frontmatter(skill_md.read_text(encoding="utf-8")).data
    except (FrontmatterError, UnicodeDecodeError, OSError):
        return True
    if not isinstance(data, dict):
        return False
    metadata = data.get("metadata")
    name = data.get("name")
    return (isinstance(metadata, dict) and metadata.get("author") == "openspec") or (
        isinstance(name, str) and name.startswith("openspec")
    )
