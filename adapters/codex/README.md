# Codex adapter

Status: stub. No generator. The `agents` target already reaches Codex: it reads `AGENTS.md` and
`.agents/skills/`.

Docs checked: 2026-12-23

Sources (developers.openai.com/codex now redirects to learn.chatgpt.com; the pages below are the
redirect targets):
- `AGENTS.md`: https://learn.chatgpt.com/docs/agent-configuration/agents-md
- Skills: https://learn.chatgpt.com/docs/build-skills
- Subagents: https://learn.chatgpt.com/docs/agent-configuration/subagents
- MCP: https://learn.chatgpt.com/docs/extend/mcp?surface=cli
- Configuration: https://learn.chatgpt.com/docs/config-file/config-reference

Most facts below come from a summary of those pages, not verbatim quotes. Read the pages again
before building a generator.

| What | Where |
| --- | --- |
| Instructions | `AGENTS.override.md` or `AGENTS.md` in each folder from the project root (usually the git root) down to the working folder, one file per folder; global file in `~/.codex` (or `CODEX_HOME`). Combined size limit `project_doc_max_bytes`, 32 KiB by default. |
| Skills | `.agents/skills/` in the working folder and each parent up to the repository root; user `~/.agents/skills/`; admin `/etc/codex/skills`. |
| Custom agents | One TOML file per agent in `.codex/agents/` (project) or `~/.codex/agents/` (user), with `name`, `description` and `developer_instructions`. |
| MCP servers | `[mcp_servers.<name>]` in `~/.codex/config.toml`, or `.codex/config.toml` in a trusted project; `command`, `args`, `env`, `env_vars` (names of variables to forward), `url`, `bearer_token_env_var`. |
| Settings | `~/.codex/config.toml` (user); `.codex/config.toml` (project, only when the project is trusted). |

Candidate work for a real adapter: generate `.codex/agents/<role>.toml` from role briefs, and
MCP tables from the neutral definitions in `mcp/servers.json`.

## Superpowers

Available for Codex: the Superpowers README lists the Codex app (official Codex plugin
marketplace) and Codex CLI (`/plugins`). Superpowers checked: 2026-12-23, in its README
(https://github.com/obra/superpowers). Install it as that README says; the commands change, so
they are not copied here. The `superpowers` instruction fragment needs no change for this tool.
