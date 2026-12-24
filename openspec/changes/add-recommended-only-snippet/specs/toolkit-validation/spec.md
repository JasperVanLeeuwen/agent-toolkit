# Spec Delta

## MODIFIED Requirements

### Requirement: Generated Claude files are current
When `pyproject.toml` has `[tool.agent-toolkit.claude]` or `.claude-plugin/` exists, `validate`
SHALL report an error for each of `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`,
`adapters/claude/settings.json` and, when there are recommended plugins,
`adapters/claude/settings-recommended.json` that is missing or differs from what `generate` would
write, and say to run `generate`. Line endings SHALL NOT count as a difference.

#### Scenario: Stale plugin manifest
- **WHEN** a role brief was added but `generate` was not run
- **THEN** `validate` reports `.claude-plugin/plugin.json` as out of date and says to run `generate`

#### Scenario: Missing recommended-only snippet
- **WHEN** `recommended-plugins` has entries and `adapters/claude/settings-recommended.json` is missing
- **THEN** `validate` reports it and says to run `generate`
