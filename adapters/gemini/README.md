# Gemini CLI adapter

Status: stub. No generator.

Docs checked: 2026-12-23

**Notice:** on that date every page of the Gemini CLI docs carried a banner saying "Gemini CLI was
replaced by Antigravity CLI on June 18th, 2026". The facts below describe Gemini CLI as its docs
still show it. Before building an adapter, check whether the replacement uses the same locations.

Sources:
- Context files: https://geminicli.com/docs/cli/gemini-md
- Skills: https://geminicli.com/docs/cli/skills
- Subagents: https://geminicli.com/docs/core/subagents
- MCP: https://geminicli.com/docs/tools/mcp-server
- Configuration: https://geminicli.com/docs/reference/configuration

| What | Where |
| --- | --- |
| Instructions | `GEMINI.md` (global `~/.gemini/GEMINI.md`, the workspace and its parents, and folders the CLI touches). To read `AGENTS.md`, set `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` in `.gemini/settings.json`. |
| Skills | Workspace `.gemini/skills/` or its alias `.agents/skills/` (the alias wins in the same tier); user `~/.gemini/skills/` or `~/.agents/skills/`. A skill asks for consent on first use. |
| Subagents | `.gemini/agents/*.md` (project) or `~/.gemini/agents/*.md` (user): frontmatter with `name` and `description`, body as the system prompt. Same shape as the toolkit's role briefs. |
| MCP servers | `mcpServers` in `.gemini/settings.json` (project) or `~/.gemini/settings.json` (user); `command`/`args`/`env`/`cwd`, `url` or `httpUrl`; `$VAR` or `${VAR}` expand. |
| Settings | Precedence, lowest first: defaults, system defaults file, user `~/.gemini/settings.json`, project `.gemini/settings.json`, system settings file, environment variables, command-line arguments. |

Candidate work for a real adapter: copy role briefs to `.gemini/agents/`, and add the
`context.fileName` setting so `AGENTS.md` is read.

## Superpowers

Available for Gemini CLI as an extension, according to the Superpowers README, which also lists
Antigravity CLI, the tool that replaced it. Superpowers checked: 2026-12-23, in its README
(https://github.com/obra/superpowers). Install it as that README says; the commands change, so
they are not copied here. The `superpowers` instruction fragment needs no change for this tool.
