# Spec Delta

## ADDED Requirements

### Requirement: Docs cover the ready check
The README's Workflow section and `docs/using-the-toolkit.md` SHALL name the `ready` skill at the
evidence step. The README's Adoption section SHALL say to list the repository's test and lint
commands in `.agents/ready.json`, and that those commands run with the user's permissions.

#### Scenario: Setting up a repository
- **WHEN** the Adoption section is read
- **THEN** it names `.agents/ready.json` and shows an example of it

### Requirement: Decision record for skill scripts
`docs/adr/` SHALL hold record **0004**, with the same headings as the other records: a script shipped
in a skill may run the commands a repository lists, while the toolkit's CLI runs only git. Its
alternatives SHALL be running only git, new toolkit commands, and git hooks only. The Status of 0002
SHALL link to it.

#### Scenario: Reading the older record
- **WHEN** ADR 0002 is read
- **THEN** its Status names 0004 as the record that amends it, and its other sections are unchanged
