# Design

## Context

Claude Code facts were quoted verbatim from https://code.claude.com/docs/en/mcp and the
settings reference, checked 2026-12-23:
- **Location.** Project servers live in `.mcp.json` at the project root, under `mcpServers`.
- **Variables.** `${VAR}` and `${VAR:-default}` expand in `command`, `args`, `env`, `url` and
  `headers`.
- **Type.** An entry with no `type` is read as stdio, and `claude mcp add-json` shows
  `"type": "stdio"`. HTTP entries need `"type": "http"`, and a `url` without a `type` is a
  configuration error.
- **Approval.** Claude asks each user to approve project servers. A cloned repository cannot
  approve its own servers: `enableAllProjectMcpServers` and `enabledMcpjsonServers` in a
  committed `.claude/settings.json` are ignored in an untrusted folder.
- **Other readers.** Copilot in VS Code also reads a workspace `.mcp.json` with `mcpServers` and
  `${NAME}`.

The installer so far owns whole files listed in the lock. `.mcp.json` is different: one file
holds the toolkit's servers and the consumer's own.

## Goals / Non-Goals

**Goals:**
- No secret can be written into a toolkit definition: the format has no field that takes a
  literal value where a credential goes, and `validate` flags token-shaped strings anywhere.
- `install` and `check` own entries, not the file. The consumer's servers and other keys are
  never changed.
- Consumers that select no MCP server see no change at all, their lock included.

**Non-Goals:**
- Writing Codex `config.toml` or Gemini `settings.json` (their notes list the formats).
- Server approval: it stays a per-user decision in Claude Code. The notes explain it.
- `sse` and `ws` transports (`sse` is deprecated); `oauth`, `timeout` and other optional fields.

## Decisions

- **Neutral format, `mcp/servers.json`:** `{"servers": {name: definition}}`.
  - A stdio definition has `command`, `args` and `env`. `env` maps the variable the server sees to
    a host variable name, so a literal value cannot be written.
  - An HTTP definition has `url` and `headers`. A header is one `${VAR}` reference with an
    optional scheme word (`Bearer ${TOKEN}`).
  - `description` is required, for the people choosing servers. It is not written to `.mcp.json`,
    whose extra-key handling the docs do not state.
- **`agent_toolkit/mcp.py`** holds the format's rules (`problems(data)` returns every violation,
  for `validate`), rendering (`entry(definition)`), and the entry hash: SHA-256 of the entry as
  canonical JSON (sorted keys, no spaces). Hashing the entry, not the file, keeps formatting and
  key order in the consumer's file out of the comparison.
- **The plan computes the entries; install merges them.** `plan()` reads `mcp/servers.json` from
  the toolkit tree and adds `mcp: {name: entry}` to the `Plan`, and `mcpServers: {name: hash}` to
  the `Lock`. `install.decide()` merges the entries into `.mcp.json`, applying the same ownership
  rules as for files:
  - absent → add;
  - identical → take over silently;
  - owned and unchanged since the lock → update;
  - adopted → update, diff shown first;
  - owned but edited by hand → refuse;
  - not owned and different → refuse, suggesting `--adopt`.

  Every MCP problem joins the same list as file problems, so one refusal still changes nothing.
- **Writing `.mcp.json`.** It is parsed with `json`, changed in place (key order kept, new
  servers appended), and written with two-space indentation, a final newline and the file's
  original line-ending style, only when an entry changes. That reformats a hand-formatted file
  the first time the toolkit changes it; the alternative, text surgery on JSON, is fragile.
- **The lock key `mcpServers`** is written only when non-empty. Existing locks therefore keep
  their bytes, and `lockVersion` stays 1. A missing key reads as no owned servers.
- **`--adopt` accepts MCP server names** as well as skill and role names, since all are
  manifest selections.
- **`check`** parses `.mcp.json` and compares each owned entry's hash with the plan. It compares
  the lock's `mcpServers` with the plan, as it does for files, and ignores everything else.
- **Secret heuristics in `validate`:** token prefixes `ghp_`, `gho_`, `ghs_`, `github_pat_`,
  `sk-`, `xoxb-`/`xoxp-`/`xoxa-`, `AKIA` followed by 16 uppercase letters or digits, `AIza`, and
  `-----BEGIN`. These catch the common slips; the format itself prevents the rest.

## Risks / Trade-offs

- [A consumer formats `.mcp.json` by hand] → It is rewritten in standard formatting only when a
  toolkit entry changes. The notes say so.
- [The consumer deletes the toolkit's entry on purpose] → `check` fails. The fix is to deselect
  the server in the manifest, which is the reviewable way to say "we don't want it".
- [Fields the format does not have yet (`timeout`, `oauth`)] → Add them to the format when a
  real server needs them.
