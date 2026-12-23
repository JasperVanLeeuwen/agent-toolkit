"""Tool-neutral MCP server definitions (`mcp/servers.json`) and their `.mcp.json` entries.

Rules (openspec/specs/mcp-servers): a definition names the environment variables a server
needs and never their values. Rendering follows Claude Code's `.mcp.json` format
(code.claude.com/docs/en/mcp, checked 2026-12-23): `mcpServers` entries with `type`, and
`${VAR}` references, which Claude expands in command, args, env, url and headers.
"""

from __future__ import annotations

import hashlib
import json
import re

from agent_toolkit.errors import UsageError
from agent_toolkit.names import is_valid_name

SERVERS_PATH = "mcp/servers.json"
MCP_JSON = ".mcp.json"  # read by Claude Code (project scope) and Copilot in VS Code
STDIO_KEYS = ("description", "command", "args", "env")
HTTP_KEYS = ("description", "url", "headers")
ENV_NAME = re.compile(r"[A-Z_][A-Z0-9_]*\Z")
REFERENCE = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*(?::-[^}]*)?\}")
BARE = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)")
HEADER = re.compile(r"(?:[A-Za-z][A-Za-z0-9-]* )?\$\{[A-Za-z_][A-Za-z0-9_]*\}\Z")
LOCAL_HTTP = re.compile(r"http://(localhost|127\.0\.0\.1)([:/]|\Z)")
SECRET = re.compile(
    r"(?<![A-Za-z0-9])(gh[pousr]_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{5,}|sk-[A-Za-z0-9]"
    r"|xox[abpr]-[A-Za-z0-9]|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{10,})|-----BEGIN"
)


# -- rules -----------------------------------------------------------------------------------


def problems(data) -> list[tuple[str | None, str]]:
    """Every rule `data` breaks, as (server name or None, message)."""
    if not isinstance(data, dict) or not isinstance(data.get("servers"), dict):
        return [(None, 'must be a JSON object with a "servers" object')]
    found: list[tuple[str | None, str]] = [(None, f'unknown key "{key}"; only "servers" is allowed')
                                           for key in data if key != "servers"]
    for name, definition in data["servers"].items():
        found.extend((name, message) for message in _definition_problems(name, definition))
    return found


def _definition_problems(name: str, definition) -> list[str]:
    found = []
    if not is_valid_name(name):
        found.append(f'"{name}" is not a valid server name (lowercase letters, digits and single hyphens)')
    if not isinstance(definition, dict):
        return found + ["must be an object"]
    description = definition.get("description")
    if not isinstance(description, str) or not description.strip():
        found.append('needs a "description" saying what the server is for')
    has_command, has_url = "command" in definition, "url" in definition
    if has_command == has_url:
        return found + ['needs exactly one of "command" (a stdio server) or "url" (an HTTP server)']
    allowed = STDIO_KEYS if has_command else HTTP_KEYS
    for key in definition:
        if key not in allowed:
            kind = "stdio" if has_command else "HTTP"
            found.append(f'unknown key "{key}" for a {kind} server; allowed: {", ".join(allowed)}')
    strings: list[str] = []
    if has_command:
        command = definition["command"]
        if not isinstance(command, str) or not command.strip():
            found.append('"command" must be a non-empty string')
        else:
            strings.append(command)
        args = definition.get("args", [])
        if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
            found.append('"args" must be a list of strings')
        else:
            strings.extend(args)
        found.extend(_env_problems(definition.get("env", {})))
    else:
        url = definition["url"]
        if not isinstance(url, str) or not (url.startswith("https://") or LOCAL_HTTP.match(url)):
            found.append('"url" must start with https:// (or http://localhost or http://127.0.0.1)')
        else:
            strings.append(url)
        found.extend(_header_problems(definition.get("headers", {})))
    for value in strings:
        found.extend(_reference_problems(value))
        if SECRET.search(value):
            found.append(f'"{value}" looks like a secret; reference an environment variable as ${{VAR}} instead')
    return found


def _env_problems(env) -> list[str]:
    if not isinstance(env, dict):
        return ['"env" must be an object mapping variable names to host environment variable names']
    found = []
    for key, value in env.items():
        if not ENV_NAME.match(key):
            found.append(f'env key "{key}" is not an environment variable name ([A-Z_][A-Z0-9_]*)')
        if not isinstance(value, str) or not ENV_NAME.match(value):
            found.append(
                f'env "{key}" must name the host environment variable that supplies it (like "GITHUB_TOKEN"), '
                "never a value"
            )
    return found


def _header_problems(headers) -> list[str]:
    if not isinstance(headers, dict):
        return ['"headers" must be an object']
    return [
        f'header "{key}" must be one environment variable reference like "${{TOKEN}}" or "Bearer ${{TOKEN}}", '
        "never a literal value"
        for key, value in headers.items()
        if not isinstance(value, str) or not HEADER.match(value)
    ]


def _reference_problems(value: str) -> list[str]:
    rest = REFERENCE.sub("", value)
    if "$" not in rest:
        return []
    bare = BARE.search(rest)
    if bare:
        return [f'"{value}": write the variable reference as ${{{bare.group(1)}}}, the form Claude Code expands']
    return [f'"{value}": a $ must start a reference written ${{VAR}} or ${{VAR:-default}}']


def load(text: str, where: str) -> dict[str, dict]:
    """The definitions in `text`, or UsageError naming every problem."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise UsageError(f"{where} is not valid JSON: {error.msg} (line {error.lineno})") from None
    found = problems(data)
    if found:
        lines = "".join(f"\n  {server + ': ' if server else ''}{message}" for server, message in found)
        raise UsageError(f"{where} is not valid:{lines}")
    return data["servers"]


# -- rendering -------------------------------------------------------------------------------


def entry(definition: dict) -> dict:
    """The `.mcp.json` `mcpServers` entry for a valid definition."""
    if "command" in definition:
        result = {"type": "stdio", "command": definition["command"]}
        if definition.get("args"):
            result["args"] = list(definition["args"])
        if definition.get("env"):
            result["env"] = {key: f"${{{value}}}" for key, value in definition["env"].items()}
        return result
    result = {"type": "http", "url": definition["url"]}
    if definition.get("headers"):
        result["headers"] = dict(definition["headers"])
    return result


def entry_hash(value) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
