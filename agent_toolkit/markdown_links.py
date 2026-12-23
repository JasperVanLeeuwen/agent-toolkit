"""Finds link targets in markdown, without a markdown library.

Covers what skills and instructions use: inline links and images (`[t](x)`, `![a](x)`, with
optional titles and `<angle brackets>`) and reference definitions (`[r]: x`). Fenced code
blocks and inline code spans are skipped, because examples there are not real links.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import unquote

_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
_CODE_SPAN = re.compile(r"(`+)(.+?)\1")
_INLINE = re.compile(
    r"!?\[(?:[^\]\\]|\\.)*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)"
)
_REFERENCE = re.compile(r" {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")


@dataclass(frozen=True)
class Link:
    target: str  # as written, without angle brackets
    line: int  # 1-based, counted in the text given to find_links


def find_links(text: str) -> list[Link]:
    links: list[Link] = []
    fence: str | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        match = _FENCE.match(line)
        if fence is None and match:
            fence = match.group(1)
            continue
        if fence is not None:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            continue
        visible = _CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line)
        for found in _INLINE.finditer(visible):
            links.append(Link(_unwrap(found.group(1)), number))
        reference = _REFERENCE.match(visible)
        if reference:
            links.append(Link(_unwrap(reference.group(1)), number))
    return links


def _unwrap(target: str) -> str:
    return target[1:-1] if target.startswith("<") and target.endswith(">") else target


def is_relative_target(target: str) -> bool:
    """True for a path into the file system; False for URLs, `//host` and `#anchors`."""
    if not target or target.startswith("#") or target.startswith("//"):
        return False
    return _SCHEME.match(target) is None


def link_path(target: str) -> str:
    """The file path part of a relative target: no #fragment or ?query, %XX decoded."""
    return unquote(re.split(r"[#?]", target, maxsplit=1)[0])
