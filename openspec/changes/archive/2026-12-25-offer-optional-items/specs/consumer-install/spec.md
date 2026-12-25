# Spec Delta

## MODIFIED Requirements

### Requirement: Idempotent, with a dry run
A second `install` with the same manifest and ref SHALL change no file. `--dry-run` SHALL print
what would be created, updated and removed, SHALL ask nothing, and SHALL change nothing. `install` SHALL write
to the manifest only to add items the user chose (see `optional-items`).

#### Scenario: Re-install
- **WHEN** `install` runs twice in a row
- **THEN** the second run reports nothing to change and no file's content changes

#### Scenario: Dry run with an added item
- **WHEN** a user runs `install --add tdd --dry-run`
- **THEN** the output lists the files of `tdd` as created, and no file has changed, the manifest included
