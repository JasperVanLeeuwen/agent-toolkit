# Spec Delta

## ADDED Requirements

### Requirement: Decision record for approved sources
`docs/adr/` SHALL hold record **0005**, with the same headings as the other records: the toolkit runs
only sources the user approved. Its alternatives SHALL be an approval file of the toolkit's own,
allowing only the started copy's source, never running the pinned release's code, and asking on the
terminal.

#### Scenario: Reading the record
- **WHEN** ADR 0005 is read
- **THEN** it says why the started copy's template source needs no approval and its folder does

### Requirement: README explains approving a source
The README's Adoption section SHALL say that the official source needs no approval, how to approve
another one, and that approval does not make it safe to work on a branch the user does not trust.

#### Scenario: Team with a fork
- **WHEN** the Adoption section is read
- **THEN** it holds the `agent-toolkit.approvedSource` command
