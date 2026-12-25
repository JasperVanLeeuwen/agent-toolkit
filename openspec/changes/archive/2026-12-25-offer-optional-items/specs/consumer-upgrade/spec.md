# Spec Delta

## MODIFIED Requirements

### Requirement: upgrade keeps the manifest's formatting
`upgrade` SHALL change only the `ref` value in the manifest file and the lists that gain an item the user chose
(see `optional-items`). The file's other keys, their order, its indentation and its line endings SHALL stay as
they were.

#### Scenario: CRLF manifest with custom layout
- **WHEN** the manifest uses CRLF line endings and lists each skill on one line
- **THEN** after `upgrade` only the `ref` value differs from the old file

### Requirement: upgrade takes the install options
`upgrade` SHALL accept the same options as `install` and pass them on: `--manifest`,
`--cache-dir`, `--add`, `--adopt`, `--migrate-claude-md` and `--keep-claude-md`. Running it without a ref
SHALL be a usage error.

#### Scenario: Adopt during an upgrade
- **WHEN** a user runs `upgrade v1.1.0 --adopt c4-architecture`
- **THEN** the hand copy of `c4-architecture` is replaced as with `install --adopt`

#### Scenario: Add during an upgrade
- **WHEN** a user runs `upgrade v1.1.0 --add tdd`
- **THEN** the manifest pins `v1.1.0` and selects `tdd`, and `tdd` is installed

#### Scenario: Missing ref
- **WHEN** a user runs `upgrade` with no ref
- **THEN** the exit code is 2
