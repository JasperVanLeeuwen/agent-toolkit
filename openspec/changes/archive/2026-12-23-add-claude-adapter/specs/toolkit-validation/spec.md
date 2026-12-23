## ADDED Requirements

### Requirement: Generated Claude files are current
When `pyproject.toml` has `[tool.agent-toolkit.claude]` or `.claude-plugin/` exists, `validate`
SHALL report an error for each of `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`
and `adapters/claude/settings.json` that is missing or differs from what `generate` would write,
and say to run `generate`. Line endings SHALL NOT count as a difference.

#### Scenario: Stale plugin manifest
- **WHEN** a role brief was added but `generate` was not run
- **THEN** `validate` reports `.claude-plugin/plugin.json` as out of date and says to run `generate`

### Requirement: Paths reserved by the plugin root
Because the plugin root is the repository root, `validate` SHALL report an error when the root
holds `hooks/`, `commands/`, `agents/`, `output-styles/`, `bin/`, `monitors/`, `.mcp.json` or
`.lsp.json`, which Claude Code would load into the plugin.

#### Scenario: Root MCP file
- **WHEN** the toolkit root has a `.mcp.json`
- **THEN** `validate` reports that every plugin user would get those MCP servers

### Requirement: Adapter notes are dated
`validate` SHALL report an error for each `adapters/<tool>/README.md` that lacks a
`Docs checked: YYYY-MM-DD` line with a valid date or has no `https://` link, and for each folder in
`adapters/` without a `README.md`.

#### Scenario: Missing date
- **WHEN** `adapters/cursor/README.md` has no `Docs checked:` line
- **THEN** `validate` reports an error naming the file
