"""`generate`: the Claude plugin marketplace, plugin manifest and settings snippet.

Rules (openspec/specs/claude-plugin): the repository root is the plugin root, so skills come
from the default `skills/` scan and every role brief is listed as an agent. Settings come from
`[tool.agent-toolkit.claude]` and `[project]` in pyproject.toml; its `recommended-plugins`
entries add plugins from other GitHub marketplaces, each pinned to a commit, to the settings
snippet. `render()` is pure and shared with `validate`, which fails when the files on disk
differ from it.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import UsageError
from agent_toolkit.names import is_valid_name
from agent_toolkit.textfiles import normalize
from agent_toolkit.toolkit_root import load_toolkit_pyproject

SUMMARY = "Write the Claude plugin manifests and settings snippet (run in the toolkit repo)."

MARKETPLACE_JSON = ".claude-plugin/marketplace.json"
PLUGIN_JSON = ".claude-plugin/plugin.json"
SETTINGS_JSON = "adapters/claude/settings.json"
RECOMMENDED_SETTINGS_JSON = "adapters/claude/settings-recommended.json"
GENERATED = (MARKETPLACE_JSON, PLUGIN_JSON, SETTINGS_JSON)
OPTIONAL_GENERATED = (RECOMMENDED_SETTINGS_JSON,)  # written only when there is something to put in it
TABLE = "[tool.agent-toolkit.claude]"
KEYS = ("marketplace", "plugin", "owner", "repository")
RECOMMENDED = "recommended-plugins"
RECOMMENDED_KEYS = ("plugin", "marketplace", "repository", "ref")

# Names Claude Code refuses for a marketplace (code.claude.com/docs/en/plugins/marketplace-reference,
# checked 2026-12-23), plus anything that would look like an official marketplace.
RESERVED = {"claude-plugins-official", "claude-code-plugins", "anthropic-marketplace", "inline", "builtin",
            "skills-dir", "synced", "claude-plugin-test"}
REPOSITORY = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
COMMIT = re.compile(r"[0-9a-f]{40}\Z")


def claude_settings(pyproject: dict) -> dict[str, str]:
    table = pyproject.get("tool", {}).get("agent-toolkit", {}).get("claude")
    if not isinstance(table, dict):
        raise UsageError(f"pyproject.toml needs a {TABLE} table with the keys {', '.join(KEYS)}")
    settings = {}
    for key in KEYS:
        value = table.get(key)
        if not isinstance(value, str) or not value.strip():
            raise UsageError(f'{TABLE} in pyproject.toml needs "{key}" as a non-empty string')
        settings[key] = value
    for key in ("marketplace", "plugin"):
        if not is_valid_name(settings[key]):
            raise UsageError(f'{TABLE} "{key}" = "{settings[key]}": use lowercase letters, digits and single hyphens')
    name = settings["marketplace"]
    if _reserved(name):
        raise UsageError(f'{TABLE} "marketplace" = "{name}" is reserved by Claude Code; choose another name')
    if not REPOSITORY.match(settings["repository"]):
        raise UsageError(f'{TABLE} "repository" must be a GitHub owner/name, not "{settings["repository"]}"')
    return settings


def _reserved(name: str) -> bool:
    return name in RESERVED or name.startswith(("claudeai-", "claude-")) or "anthropic" in name


def recommended_plugins(pyproject: dict, own_marketplace: str) -> list[dict[str, str]]:
    """The checked `recommended-plugins` entries, in order: plugins from other GitHub marketplaces,
    each pinned to a commit, that the settings snippet enables next to the toolkit's own plugin."""
    table = pyproject.get("tool", {}).get("agent-toolkit", {}).get("claude", {})
    entries = table.get(RECOMMENDED, [])
    shape = (f'{TABLE} "{RECOMMENDED}" must be an array of tables, each with the string keys '
             f'{", ".join(RECOMMENDED_KEYS)} ([[tool.agent-toolkit.claude.{RECOMMENDED}]])')
    if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
        raise UsageError(shape)
    result, sources, seen = [], {}, set()
    for index, entry in enumerate(entries, 1):
        where = f'{TABLE} "{RECOMMENDED}" entry {index}'
        for key in RECOMMENDED_KEYS:
            value = entry.get(key)
            if not isinstance(value, str) or not value.strip():
                raise UsageError(f'{where} needs "{key}" as a non-empty string; {shape}')
        for key in ("plugin", "marketplace"):
            if not is_valid_name(entry[key]):
                raise UsageError(f'{where}: "{key}" = "{entry[key]}": use lowercase letters, digits and single hyphens')
        if not COMMIT.match(entry["ref"]):
            raise UsageError(f'{where}: "ref" = "{entry["ref"]}" must be a full 40-character lowercase commit SHA: '
                             'a tag or branch can be moved (Claude Code v2.1.324 or later loads a SHA)')
        if not REPOSITORY.match(entry["repository"]):
            raise UsageError(f'{where}: "repository" must be a GitHub owner/name, not "{entry["repository"]}"')
        marketplace = entry["marketplace"]
        if _reserved(marketplace):
            raise UsageError(f'{where}: marketplace "{marketplace}" is reserved by Claude Code')
        if marketplace == own_marketplace:
            raise UsageError(f'{where}: marketplace "{marketplace}" is the toolkit\'s own; recommend plugins '
                             'from other marketplaces only')
        source = (entry["repository"], entry["ref"])
        if sources.setdefault(marketplace, source) != source:
            first = sources[marketplace]
            raise UsageError(f'{where}: marketplace "{marketplace}" is given a different source '
                             f'({source[0]} at {source[1]}) than before ({first[0]} at {first[1]})')
        key = f'{entry["plugin"]}@{marketplace}'
        if key in seen:
            raise UsageError(f'{where}: "{key}" is recommended twice')
        seen.add(key)
        result.append({k: entry[k] for k in RECOMMENDED_KEYS})
    return result


def _json(data: dict) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def render(root: Path, pyproject: dict) -> dict[str, bytes]:
    """{repo-relative path: exact bytes} of every generated file."""
    settings = claude_settings(pyproject)
    recommended = recommended_plugins(pyproject, settings["marketplace"])
    project = pyproject.get("project", {})
    version = project.get("version")
    if not isinstance(version, str) or not version:
        raise UsageError('pyproject.toml needs [project] "version" to generate the plugin manifest')
    description = project.get("description") if isinstance(project.get("description"), str) else None
    license_id = project.get("license") if isinstance(project.get("license"), str) else None
    roles_dir = root / "roles"
    roles = sorted(p.stem for p in roles_dir.glob("*.md")) if roles_dir.is_dir() else []

    entry = {"name": settings["plugin"], "source": "./"}
    marketplace = {"name": settings["marketplace"], "owner": {"name": settings["owner"]}}
    if description:
        marketplace["description"] = description
        entry["description"] = description
    marketplace["plugins"] = [entry]

    plugin = {"name": settings["plugin"], "version": version}
    if description:
        plugin["description"] = description
    plugin["author"] = {"name": settings["owner"]}
    if license_id:
        plugin["license"] = license_id
    if roles:
        plugin["agents"] = [f"./roles/{name}.md" for name in roles]

    marketplaces = {
        settings["marketplace"]: {
            "source": {"source": "github", "repo": settings["repository"], "ref": f"v{version}"},
        },
    }
    enabled = {f"{settings['plugin']}@{settings['marketplace']}": True}
    for entry in recommended:
        marketplaces.setdefault(entry["marketplace"], {
            "source": {"source": "github", "repo": entry["repository"], "ref": entry["ref"]},
        })
        enabled[f"{entry['plugin']}@{entry['marketplace']}"] = True
    snippet = {"extraKnownMarketplaces": marketplaces, "enabledPlugins": enabled}
    files = {MARKETPLACE_JSON: _json(marketplace), PLUGIN_JSON: _json(plugin), SETTINGS_JSON: _json(snippet)}
    if recommended:
        # For repositories that install the toolkit: the full snippet would also enable the
        # toolkit's own plugin and load every installed skill twice.
        files[RECOMMENDED_SETTINGS_JSON] = _json({
            "extraKnownMarketplaces": {e["marketplace"]: marketplaces[e["marketplace"]] for e in recommended},
            "enabledPlugins": {f"{e['plugin']}@{e['marketplace']}": True for e in recommended},
        })
    return files


def stale(root: Path, files: dict[str, bytes]) -> list[tuple[str, str]]:
    """(create | update, path) for each generated file that is missing or differs (line endings aside)."""
    result = []
    for path, data in files.items():
        target = root / path
        if not target.is_file():
            result.append(("create", path))
        elif normalize(target.read_bytes()) != data:
            result.append(("update", path))
    return result


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit generate", SUMMARY)
    parser.add_argument("--root", default=".", help="Toolkit repository root (default: current folder).")
    args = parse(parser, ctx)
    if args is None:
        return 0
    root = (ctx.cwd / args.root).resolve()
    files = render(root, load_toolkit_pyproject(root))
    changes = stale(root, files)
    if not changes:
        ctx.stdout.write("generate: up to date; nothing to change\n")
        return 0
    for kind, path in changes:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(files[path])
        ctx.stdout.write(f"  {kind} {path}\n")
    ctx.stdout.write(f"generate: {len(changes)} file{'s' if len(changes) != 1 else ''} written\n")
    return 0
