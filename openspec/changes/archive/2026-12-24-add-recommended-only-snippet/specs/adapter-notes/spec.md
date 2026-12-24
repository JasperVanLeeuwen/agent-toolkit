# Spec Delta

## ADDED Requirements

### Requirement: Claude notes name the snippet for each route
`adapters/claude/README.md` SHALL tell a repository that installs the toolkit with the `claude`
target to paste `adapters/claude/settings-recommended.json`, not `settings.json`. It SHALL say that
`settings.json` also enables the toolkit's own plugin, which would load every installed skill
twice.

#### Scenario: Consumer with installed copies
- **WHEN** a maintainer of a repository that installs the toolkit reads the Claude notes
- **THEN** they are told to paste `settings-recommended.json`, and why not `settings.json`
