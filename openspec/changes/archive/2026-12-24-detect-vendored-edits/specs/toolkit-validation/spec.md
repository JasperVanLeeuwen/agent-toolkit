# Spec Delta

## MODIFIED Requirements

### Requirement: Vendored content provenance
When `vendor/vendor.json` exists, each entry in its `vendored` list SHALL have non-empty string
fields `name`, `path`, `source`, `commit` (7 to 40 hex characters) and `license`, a
`localChanges` list of strings, a `files` object mapping each file's path to `sha256:` and 64
lowercase hex characters, and, when present, a `recordedLocalChanges` list of strings; its `path`
SHALL exist inside the repository.

#### Scenario: Missing license
- **WHEN** a vendored entry has no `license`
- **THEN** `validate` reports an error naming the entry and the missing field

#### Scenario: Path missing
- **WHEN** a vendored entry's `path` does not exist
- **THEN** `validate` reports an error naming the entry and the path

#### Scenario: No recorded hashes
- **WHEN** a vendored entry has no `files`
- **THEN** `validate` reports an error naming the entry and saying to run `vendor update <name> --commit <commit>`, or `vendor record <name>` when `localChanges` is not empty

## ADDED Requirements

### Requirement: Vendored files match their recorded hashes
For each entry whose `path` exists and whose `files` is well formed, `validate` SHALL report an
error naming every file in the path that was changed, added or removed compared with `files`,
hashing text with LF line endings so a CRLF checkout is not a change.

#### Scenario: Unrecorded edit
- **WHEN** a vendored file was edited and `localChanges` is empty
- **THEN** `validate` reports an error naming the file and pointing at `vendor update` and `vendor record`

#### Scenario: Edit after a recorded change
- **WHEN** `localChanges` lists a change that `vendor record` recorded, and another file is then edited
- **THEN** `validate` reports an error naming the newly edited file

#### Scenario: CRLF checkout
- **WHEN** the vendored text files are checked out with CRLF line endings and are otherwise unchanged
- **THEN** `validate` reports no error for them
