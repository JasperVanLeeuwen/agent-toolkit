# Generic `.agents/` target

Status: working. `install` with target `agents` writes skills to `.agents/skills/<name>/` and
role briefs to `.agents/roles/<name>.md`, and every target gets the managed block in `AGENTS.md`.

Docs checked: 2026-12-23

Sources: each tool's own notes in `adapters/<tool>/README.md`, and the Agent Skills
specification at https://agentskills.io/specification.

## Who reads what

| Tool | `AGENTS.md` | `.agents/skills/` | Verified |
| --- | --- | --- | --- |
| Claude Code | by itself only without a `CLAUDE.md`; `install` makes `CLAUDE.md` import `@AGENTS.md` | no: reads `.claude/skills/` (target `claude`) | yes |
| Codex | yes, from the project root down to the working folder | yes, from the working folder up to the repository root | yes |
| GitHub Copilot | yes: cloud agent, CLI and VS Code chat; nearest file wins | yes, as a project skill folder (support varies by surface) | yes |
| Gemini CLI | only if `context.fileName` in `.gemini/settings.json` includes `AGENTS.md` | yes, as the workspace alias of `.gemini/skills/` | yes, but see the replacement notice in `adapters/gemini/README.md` |
| Cursor | not verified | not verified | no: its docs could not be read |

## Role briefs

`.agents/roles/` is the toolkit's own neutral folder; no tool reads it by itself. Point an agent at
a brief ("follow `.agents/roles/reviewer.md`") or use the tool's own agent format:
`.claude/agents/` (Claude, installed by target `claude`), `.github/agents/*.agent.md` (Copilot),
`.codex/agents/*.toml` (Codex) and `.gemini/agents/*.md` (Gemini CLI).
