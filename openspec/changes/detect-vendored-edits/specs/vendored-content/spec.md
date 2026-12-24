# Spec Delta

## ADDED Requirements

### Requirement: Entries record their file hashes
Whenever `vendor add` or `vendor update` writes an entry, it SHALL set the entry's `files` to a
map from each vendored file's path, relative to the entry's `path`, to `sha256:` and the SHA-256
of the file as written, text hashed with LF line endings. `vendor update` SHALL treat an entry
whose `files` does not match the upstream files as not yet current.

#### Scenario: Hashes after add and update
- **WHEN** `vendor add demo ... --commit v1` runs, and later `vendor update demo --commit v2`
- **THEN** after each, `files` lists exactly the vendored files, each with the hash of its content at that commit

#### Scenario: Entry without hashes
- **WHEN** the folder matches the recorded commit but the entry has no `files`
- **THEN** `vendor update` to that commit writes `files` and changes no vendored file

### Requirement: Record a deliberate local change
`vendor record <name>` SHALL set the entry's `files` to the hashes of the files in its `path` as
they are now, store a copy of `localChanges` as `recordedLocalChanges`, print each changed, added
and removed path, and fetch nothing. It SHALL exit 1 and write nothing when the files differ from
`files` and `localChanges` is empty or equal to `recordedLocalChanges`, and say there is nothing to
record when they match. `vendor update` SHALL remove `recordedLocalChanges` when it writes.

#### Scenario: Listed change recorded
- **WHEN** a vendored file was edited, the edit is listed in `localChanges`, and `vendor record demo` runs
- **THEN** `files` holds the edited file's new hash and the output names the file

#### Scenario: Unlisted change refused
- **WHEN** a vendored file was edited, `localChanges` is empty, and `vendor record demo` runs
- **THEN** it exits 1, names the file, says to list the change in `localChanges` first, and writes nothing

#### Scenario: Later edit without a new listing
- **WHEN** a listed change was recorded, another file is then edited, and `vendor record demo` runs with `localChanges` unchanged
- **THEN** it exits 1, names the newly edited file, and writes nothing
