## ADDED Requirements

### Requirement: Vendored content carries its license
For each entry in `vendor/vendor.json` whose `path` exists, `validate` SHALL report an error when
the folder (or file's folder) has no license file named `LICENSE`, `LICENCE` or `COPYING`, with or
without an extension, in any letter case.

#### Scenario: License file missing
- **WHEN** a vendored skill folder has no license file
- **THEN** `validate` reports an error naming the entry and suggesting `vendor update` to restore it

### Requirement: Core fragment exists
When `instructions/` holds any fragment, `validate` SHALL report an error if
`instructions/core.md` does not exist, because `install` always includes it.

#### Scenario: Core missing
- **WHEN** `instructions/` has `workflow.md` but no `core.md`
- **THEN** `validate` reports an error that `instructions/core.md` is required

### Requirement: Consumer templates work
When `templates/consumer/AGENTS.md` exists, `validate` SHALL report an error unless it holds
exactly one `<!-- agent-toolkit:begin -->` line followed by one `<!-- agent-toolkit:end -->`
line. When `templates/consumer/toolkit.json` exists, `validate` SHALL report an error unless it
loads as a consumer manifest and every instruction, skill and role it selects exists in the tree.

#### Scenario: Template without markers
- **WHEN** the `AGENTS.md` template has no markers
- **THEN** `validate` reports an error naming the template

#### Scenario: Manifest template selects a missing skill
- **WHEN** the manifest template selects a skill that `skills/` does not have
- **THEN** `validate` reports an error naming the template and the skill
