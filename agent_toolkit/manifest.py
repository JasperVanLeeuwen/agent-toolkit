"""The consumer manifest (`.agents/toolkit.json`) and lock (`.agents/toolkit.lock.json`)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from agent_toolkit.errors import UsageError
from agent_toolkit.names import is_valid_name
from agent_toolkit.textfiles import sentenceless

MANIFEST_PATH = ".agents/toolkit.json"
LOCK_PATH = ".agents/toolkit.lock.json"
TARGETS = ("agents", "claude")
LIST_KEYS = ("instructions", "skills", "roles", "mcp", "targets")
KEYS = ("source", "ref", *LIST_KEYS)
LOCK_VERSION = 1


@dataclass(frozen=True)
class Manifest:
    source: str
    ref: str
    instructions: tuple[str, ...] = ()
    skills: tuple[str, ...] = ()
    roles: tuple[str, ...] = ()
    mcp: tuple[str, ...] = ()
    targets: tuple[str, ...] = ()


@dataclass(frozen=True)
class Lock:
    source: str
    ref: str
    commit: str
    selected: dict
    files: dict = field(default_factory=dict)  # repo-relative path -> "sha256:<hex>"
    agents_md: str | None = None  # hash of the managed AGENTS.md block
    mcp_servers: dict = field(default_factory=dict)  # .mcp.json server name -> hash of its entry


REF = re.compile(r"[A-Za-z0-9._/@+-]+")  # git also takes searches and ranges, which can hold any text


def refuse_odd_ref(ref: str, name: str) -> None:
    """Refuses a ref that is not a plain name: it is printed and written to files. `name` says which one it is."""
    if not REF.fullmatch(ref):
        raise UsageError(f"{name} must be a plain tag, branch or commit name: only ASCII letters, digits and "
                         ". _ / @ + - are allowed")


def load_manifest(path: Path) -> Manifest:
    if not path.is_file():
        raise UsageError(f"no manifest at {path}; create it with `init` (or see templates/consumer/toolkit.json)")
    return parse_manifest(path.read_text(encoding="utf-8"), path)


def refuse_control_characters(data, path) -> None:
    """Refuses JSON whose text could clear the terminal or add lines of its own to the output."""
    if isinstance(data, str):
        if not data.isprintable():
            raise UsageError(f"{path} holds control characters or invisible ones in a name or value; remove them")
    elif isinstance(data, (dict, list)):
        for item in data:
            refuse_control_characters(item, path)
            if isinstance(data, dict):
                refuse_control_characters(data[item], path)


def parse_manifest(text: str, path) -> Manifest:
    """The manifest in `text`; `path` only names it in errors."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise UsageError(f"{path} is not valid JSON: {error.msg} (line {error.lineno})") from None
    if not isinstance(data, dict):
        raise UsageError(f"{path} must be a JSON object")
    refuse_control_characters(data, path)
    for key in data:
        if key not in KEYS:
            raise UsageError(f'{path}: unknown key "{sentenceless(key)}"; allowed keys are {", ".join(KEYS)}')
    for key in ("source", "ref"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise UsageError(f'{path}: "{key}" must be a non-empty string')
    refuse_odd_ref(data["ref"], f'{path}: "ref"')
    if data["source"].lstrip().startswith("-"):
        raise UsageError(f'{path}: "source" must not start with "-": git would read it as an option')
    lists = {key: _names(path, data, key) for key in LIST_KEYS}
    if not lists["targets"]:
        raise UsageError(f'{path}: "targets" must list at least one of {", ".join(TARGETS)}')
    for target in lists["targets"]:
        if target not in TARGETS:
            raise UsageError(f'{path}: "{sentenceless(target)}" is not a supported target; supported: {", ".join(TARGETS)}')
    for skill in lists["skills"]:
        if skill.startswith("openspec"):
            raise UsageError(
                f'{path}: skill "{skill}": OpenSpec skills come from `openspec update`, not the toolkit; '
                "remove it from the manifest"
            )
    if lists["mcp"] and "claude" not in lists["targets"]:
        raise UsageError(
            f'{path}: MCP servers are written to .mcp.json for the `claude` target; add "claude" to "targets" '
            'or leave "mcp" empty'
        )
    return Manifest(data["source"], data["ref"], **{k: tuple(v) for k, v in lists.items()})


def _names(path: Path, data: dict, key: str) -> list[str]:
    value = data.get(key, [])
    if not isinstance(value, list):
        raise UsageError(f'{path}: "{key}" must be a list')
    seen = []
    for item in value:
        if not isinstance(item, str):
            raise UsageError(f'{path}: "{key}" must be a list of names')
        if key != "targets" and not is_valid_name(item):
            raise UsageError(f'{path}: "{sentenceless(item)}" in "{key}" is not a valid name (lowercase letters, digits, hyphens)')
        if item in seen:
            raise UsageError(f'{path}: "{key}" lists "{sentenceless(item)}" twice')
        seen.append(item)
    return seen


def effective_selections(manifest: Manifest) -> dict:
    """What install acts on: the manifest's lists, with `core` always first among instructions."""
    instructions = ["core", *[name for name in manifest.instructions if name != "core"]]
    return {
        "instructions": instructions,
        "skills": list(manifest.skills),
        "roles": list(manifest.roles),
        "mcp": list(manifest.mcp),
        "targets": list(manifest.targets),
    }


def load_lock(path: Path) -> Lock | None:
    if not path.exists():
        return None
    problem = f"lock file {path} is not valid; restore it from git or delete it and run install"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise UsageError(problem) from None
    refuse_control_characters(data, path)
    try:
        lock = Lock(
            source=data["source"],
            ref=data["ref"],
            commit=data["commit"],
            selected=data["selected"],
            files=data["files"],
            agents_md=data.get("agentsMd"),
            mcp_servers=data.get("mcpServers", {}),
        )
    except (KeyError, TypeError):
        raise UsageError(problem) from None
    valid = (
        all(isinstance(v, str) for v in (lock.source, lock.ref, lock.commit))
        and isinstance(lock.selected, dict)
        and isinstance(lock.files, dict)
        and all(isinstance(k, str) and isinstance(v, str) for k, v in lock.files.items())
        and (lock.agents_md is None or isinstance(lock.agents_md, str))
        and isinstance(lock.mcp_servers, dict)
        and all(isinstance(k, str) and isinstance(v, str) for k, v in lock.mcp_servers.items())
    )
    if not valid:
        raise UsageError(problem)
    return lock


def dump_lock(lock: Lock) -> bytes:
    data = {
        "lockVersion": LOCK_VERSION,
        "generatedBy": "agent-toolkit: do not edit; run install",
        "source": lock.source,
        "ref": lock.ref,
        "commit": lock.commit,
        "selected": lock.selected,
        "files": dict(sorted(lock.files.items())),
        "agentsMd": lock.agents_md,
    }
    if lock.mcp_servers:  # only when owned, so locks without MCP keep their bytes
        data["mcpServers"] = dict(sorted(lock.mcp_servers.items()))
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


_JSON_STRING = r'"(?:[^"\\]|\\.)*"'


def set_json_string(text: str, key: str, value: str) -> tuple[str, bool]:
    """`text` (a JSON object) with the top-level `key` set to the string `value`.

    Only that value's characters change, so the file keeps its layout, key order and line
    endings. Returns (new text, reformatted): when no single in-place edit gives exactly the
    wanted object, the whole object is written again with two-space indents instead.
    """
    wanted = dict(json.loads(text), **{key: value})
    pattern = re.compile(rf'("{re.escape(key)}"\s*:\s*){_JSON_STRING}')
    new_value = json.dumps(value, ensure_ascii=False)
    candidates = []
    for match in pattern.finditer(text):
        edited = text[: match.start()] + match.group(1) + new_value + text[match.end():]
        try:
            if json.loads(edited) == wanted:
                candidates.append(edited)
        except json.JSONDecodeError:
            continue
    if len(candidates) == 1:
        return candidates[0], False
    return _written_again(text, wanted), True


def add_json_name(text: str, key: str, name: str) -> tuple[str, bool]:
    """`text` (a JSON object) with `name` added to the top-level list `key`, as `set_json_string` does it.

    The list holds plain names. A new name gets the spacing of the names before it; a missing list is
    added at the end.
    """
    data = json.loads(text)
    wanted = dict(data, **{key: [*data.get(key, []), name]})
    new_name = json.dumps(name, ensure_ascii=False)
    edits = []
    if key in data:
        for match in re.finditer(rf'"{re.escape(key)}"\s*:\s*\[([^\]]*)\]', text):
            edits.append(text[: match.start(1)] + _with_name(match.group(1), new_name) + text[match.end(1):])
    else:
        body, end = re.fullmatch(r"(.*\S)(\s*\}\s*)", text, re.DOTALL).groups()
        spacing = re.match(r"\s*\{(\s*)", text).group(1) or " "
        edits.append(f"{body},{spacing}{json.dumps(key)}: [{new_name}]{end}")
    candidates = []
    for edited in edits:
        try:
            if json.loads(edited) == wanted:
                candidates.append(edited)
        except json.JSONDecodeError:
            continue
    if len(candidates) == 1:
        return candidates[0], False
    return _written_again(text, wanted), True


def _with_name(names: str, new_name: str) -> str:
    """The inside of a JSON list of names, with one more name at the end."""
    if not names.strip():
        return new_name
    body = names.rstrip()
    gaps = set(re.findall(r",(\s*)", body))
    if not gaps:  # one name: a line of its own means one line for each
        first = names[: len(names) - len(names.lstrip())]
        gaps = {first if "\n" in first else " "}
    return f"{body},{gaps.pop() if len(gaps) == 1 else ' '}{new_name}{names[len(body):]}"


def _written_again(text: str, wanted: dict) -> str:
    newline = "\r\n" if "\r\n" in text else "\n"
    dumped = json.dumps(wanted, indent=2, ensure_ascii=False) + "\n"
    return dumped.replace("\n", newline)
