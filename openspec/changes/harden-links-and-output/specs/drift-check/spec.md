# Spec Delta

## ADDED Requirements

### Requirement: Linked copies fail the check
`check` SHALL refuse, with exit code 2 and without following it, a link in a place that `install` would refuse
for the same manifest and lock (see `consumer-install`), and name every link found.

#### Scenario: Skills behind a link
- **WHEN** `.claude/skills` is a link to a folder that holds exact copies of the generated files
- **THEN** `check` exits 2 and names `.claude/skills`

#### Scenario: The consumer's own link
- **WHEN** the only link in the repository is a skill that the toolkit does not manage
- **THEN** `check` exits 0
