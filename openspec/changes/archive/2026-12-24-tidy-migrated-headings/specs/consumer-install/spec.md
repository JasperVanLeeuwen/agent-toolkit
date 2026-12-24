# Spec Delta

## ADDED Requirements

### Requirement: Migrated headings sit below the migrated section
When `--migrate-claude-md` moves content into `AGENTS.md`, `install` SHALL drop a level-1 heading
on the content's first non-blank line unless nothing else follows it, and move the remaining
headings down so that none is above `###` and none below `######`. Lines inside fenced code
blocks SHALL be left as they are.

#### Scenario: Title, sections and a code block
- **WHEN** `CLAUDE.md` is `# My app`, then `## Rules` with a rule, then a fenced shell block containing `# install deps`, and `--migrate-claude-md` is given
- **THEN** `AGENTS.md` has `## Migrated from CLAUDE.md` followed by `### Rules` and the rule, no `# My app`, and the fenced block unchanged

#### Scenario: Several level-1 headings
- **WHEN** `CLAUDE.md` is `# My app`, then `# Setup` with a rule, and `--migrate-claude-md` is given
- **THEN** the migrated section holds `### Setup` and the rule, and no `# My app`

#### Scenario: Only a title
- **WHEN** `CLAUDE.md` is only `# My app` and `--migrate-claude-md` is given
- **THEN** the migrated section holds `### My app`
