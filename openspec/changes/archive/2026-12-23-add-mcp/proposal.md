# Proposal

## Why

Agents in consumer repos need the same MCP servers, configured the same way, and the
configuration must never carry secrets. Today the manifest's `mcp` list must stay empty. The
toolkit needs a tool-neutral place to define servers by the environment variables they need, and
`install` and `check` need to put them into the file Claude Code reads, `.mcp.json`. That file is
shared with the consumer's own servers, so the toolkit must change only the entries it owns.

## What Changes

- `mcp/servers.json` in the toolkit: neutral server definitions. A stdio server has `command`,
  optional `args`, and `env` mapping each variable the server sees to the name of a host
  environment variable. An HTTP server has `url` and optional `headers`, whose values reference
  variables as `${VAR}`. Every server has a `description`. No literal values are allowed where a
  secret could go.
- `validate` checks that file: shape, names, variable references, and strings that look like
  secrets (known token prefixes, private keys).
- The manifest's `mcp` list selects servers by name. Selecting any requires the `claude` target.
- `install` merges the selected servers into `.mcp.json` under `mcpServers`:
  - each entry gets `"type": "stdio"` or `"type": "http"`, and variables become `${VAR}`;
  - the consumer's own servers and other keys are kept, as is the file's line-ending style;
  - the lock records a hash of each entry the toolkit owns;
  - a server name that already exists and was not written by the toolkit is refused unless
    `--adopt <name>` is given;
  - an owned entry edited by hand is not overwritten or removed;
  - deselected owned entries are removed, and the file too if nothing else is left in it.
- `check` fails when an owned entry is missing or differs from what the locked commit produces.
- `mcp/README.md` documents the format. The Claude notes say that each user approves project
  servers once, and that a repository cannot approve its own.
- No seed server ships: `mcp/servers.json` starts empty.

## Capabilities

### New Capabilities
- `mcp-servers`: the neutral MCP definition format and how it becomes `.mcp.json` entries.

### Modified Capabilities
- `consumer-manifest`: `mcp` selects servers (needs the `claude` target); the lock records the
  owned MCP entries.
- `consumer-install`: merging into `.mcp.json` without touching the consumer's own servers.
- `drift-check`: owned MCP entries must match the locked commit.
- `toolkit-validation`: checks `mcp/servers.json`.

## Impact

- New module `agent_toolkit/mcp.py`.
- Changes to `manifest.py` (lift the restriction, lock field), `plan.py` (MCP entries),
  `install.py` (merge, `--adopt`), `check.py` and `validate.py`.
- New `mcp/servers.json` and `mcp/README.md`. Notes added to `adapters/claude/README.md`.
- Existing locks without MCP entries stay byte-for-byte the same: the lock's `mcpServers` key is
  written only when the toolkit owns at least one server.
