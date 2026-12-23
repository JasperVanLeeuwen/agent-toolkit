# GitHub Copilot adapter

Status: stub. No generator. The `agents` target already reaches Copilot: it reads `AGENTS.md`
and `.agents/skills/`.

Docs checked: 2026-12-23

Sources:
- Repository instructions: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- Which surface reads which file: https://docs.github.com/en/copilot/reference/custom-instructions-support
- Agent Skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills and https://code.visualstudio.com/docs/agents/reference/agent-skills-reference
- Custom agents: https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/create-custom-agents and https://docs.github.com/en/copilot/reference/custom-agents-configuration
- MCP in VS Code: https://code.visualstudio.com/docs/agents/reference/mcp-configuration

| What | Where |
| --- | --- |
| Instructions | `.github/copilot-instructions.md`; `.github/instructions/*.instructions.md` with `applyTo` globs; `AGENTS.md` anywhere in the repository (the nearest one wins), or one root `CLAUDE.md` or `GEMINI.md`. The cloud agent and the CLI read all of these; VS Code chat reads `AGENTS.md` but not `CLAUDE.md` or `GEMINI.md`; GitHub.com chat reads only `copilot-instructions.md`. |
| Skills | Project: `.github/skills/`, `.claude/skills/` or `.agents/skills/` (support depends on the surface); personal: `~/.copilot/skills/` or `~/.agents/skills/`. |
| Custom agents | `.github/agents/<name>.agent.md`; frontmatter `description` is required, `name` is optional (defaults to the file name); prompt at most 30,000 characters. |
| MCP servers | VS Code with Copilot: workspace `.mcp.json` with `mcpServers` and `${NAME}` or `${NAME:-default}`, or `~/.copilot/mcp-config.json`; `.vscode/mcp.json` (`servers`, `${env:NAME}`) is the older editor format. The cloud agent's repository-level MCP setup was not read. |

Note: Copilot reads `.claude/skills/` too, so a repository with both targets may show each skill
twice in surfaces that scan both folders. Not verified per surface.

Candidate work for a real adapter: generate `.github/agents/<role>.agent.md` from role briefs.

## Superpowers

Available for GitHub Copilot CLI, according to the Superpowers README, from the
`obra/superpowers-marketplace` marketplace. Other Copilot surfaces are not mentioned. Superpowers
checked: 2026-12-23, in its README (https://github.com/obra/superpowers). Install it as that
README says; the commands change, so they are not copied here. The `superpowers` instruction
fragment needs no change for this tool.
