# consumer-upgrade Specification

## Purpose

Moves a consumer repo to another toolkit ref as one explicit, reviewable change. The manifest's
pin and the generated files it produces always change together, or not at all.

## Requirements

### Requirement: upgrade moves the pin and reinstalls
`agent-toolkit upgrade <ref>` SHALL set the manifest's `ref` to `<ref>` and then install from
it, exactly as `install` would with that manifest, including the handover to the new ref's own
code. On success the manifest, the lock and the generated files all reflect `<ref>`, and `check`
passes.

#### Scenario: Upgrade to a newer tag
- **WHEN** a consumer installed at `v1.0.0` runs `upgrade v1.1.0`
- **THEN** the manifest pins `v1.1.0` and the lock records the commit of `v1.1.0`
- **AND** the generated files match what `v1.1.0` produces and `check` exits 0

#### Scenario: Upgrade to the ref already pinned
- **WHEN** a consumer runs `upgrade` with the ref its manifest already pins
- **THEN** the manifest is unchanged and the command behaves as `install`

### Requirement: upgrade changes nothing when it fails
When `install` refuses or fails during `upgrade`, the manifest SHALL be left byte-for-byte as it
was before the command, and the exit code SHALL be the one `install` gave. Refusals include a
hand-edited generated file and an unknown selection, and failures include an unknown ref.

#### Scenario: Hand-edited generated file
- **WHEN** a generated skill file was edited and the user runs `upgrade v1.1.0`
- **THEN** the exit code is 1, the edit is reported, and the manifest still pins the old ref

#### Scenario: Unknown ref
- **WHEN** the user runs `upgrade v9.9.9` and the toolkit has no such ref
- **THEN** the exit code is nonzero and the manifest is unchanged

### Requirement: upgrade keeps the manifest's formatting
`upgrade` SHALL change only the `ref` value in the manifest file and the lists that gain an item the user chose
(see `optional-items`). The file's other keys, their order, its indentation and its line endings SHALL stay as
they were.

#### Scenario: CRLF manifest with custom layout
- **WHEN** the manifest uses CRLF line endings and lists each skill on one line
- **THEN** after `upgrade` only the `ref` value differs from the old file

### Requirement: upgrade dry run
`upgrade <ref> --dry-run` SHALL print what `install --dry-run` prints for the new ref, and SHALL
leave every file byte-for-byte unchanged, the manifest included.

#### Scenario: Preview an upgrade
- **WHEN** a user runs `upgrade v1.1.0 --dry-run`
- **THEN** the output lists the files that would change
- **AND** no file in the repo has changed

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
