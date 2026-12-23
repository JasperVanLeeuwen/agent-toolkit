# vendored-content Specification

## Purpose

Third-party content, such as a skill from another repository, is brought into the toolkit and
refreshed with a command rather than by hand, so that every refresh is a reviewable diff and
the toolkit always records where the content came from, at which commit, and under which license.

## Requirements

### Requirement: Vendor a new entry
`vendor add <name> --source <url-or-path> --subpath <path> --commit <ref> --license <spdx>` SHALL
resolve `<ref>` in the source with git, copy every file under `<subpath>` at that commit into
`--path` (default `skills/<name>`), and add an entry to `vendor/vendor.json` with `name`, `path`,
`source`, `subpath`, the full 40-character `commit`, `license` and an empty `localChanges` list,
creating the file when it does not exist.

#### Scenario: First vendoring
- **WHEN** `vendor add demo --source <repo> --subpath skills/demo --commit v1 --license MIT` runs
  in the toolkit repository
- **THEN** `skills/demo/` holds the upstream files, `vendor/vendor.json` lists `demo` with the full
  commit ID of `v1`, and the added files are listed in the output

### Requirement: Vendor add refuses unsafe targets
`vendor add` SHALL exit 2 and write nothing when the name is already listed or is not a valid
skill name, the target folder already holds files, the subpath or path leaves its repository, or
the subpath does not exist at the resolved commit.

#### Scenario: Name already vendored
- **WHEN** `vendor add` names an entry that `vendor/vendor.json` already lists
- **THEN** it exits 2, says to use `vendor update`, and changes nothing

#### Scenario: Subpath missing upstream
- **WHEN** the subpath does not exist at the resolved commit
- **THEN** it exits 2 naming the subpath and the commit, and changes nothing

#### Scenario: Unknown ref
- **WHEN** the ref does not exist in the source
- **THEN** it exits 3 and changes nothing

### Requirement: Refresh an entry
`vendor update <name> --commit <ref>` SHALL resolve `<ref>` in the entry's source, replace the
contents of the entry's `path` with the files under its `subpath` at that commit (removing files
that are no longer upstream), print a unified diff of every changed text file and the list of
added, removed and changed files, and set the entry's `commit` to the full commit ID. Other
entries and fields SHALL be kept as they are. An unknown name SHALL exit 2 listing the vendored
names.

#### Scenario: New upstream commit
- **WHEN** upstream changed one file, added one and removed one, and `vendor update demo --commit v2` runs
- **THEN** the folder matches upstream at `v2`, the output has a unified diff of the changed file and
  names the added and removed files, and `vendor.json` records the commit of `v2`

#### Scenario: Already current
- **WHEN** the folder already matches the requested commit
- **THEN** the output says nothing changed and no file is written

#### Scenario: Local edit restored
- **WHEN** a vendored file was edited by hand, `localChanges` is empty, and `vendor update` runs for the recorded commit
- **THEN** the diff shows the edit being undone and the file matches upstream again

### Requirement: Recorded local changes are not overwritten silently
`vendor update` SHALL refuse with exit 1, writing nothing, when the entry's `localChanges` list is
not empty, naming the recorded changes. With `--force` it SHALL update, empty `localChanges`, and
print the discarded changes so they can be applied again.

#### Scenario: Entry with local changes
- **WHEN** `localChanges` lists "shortened the description" and `vendor update` runs without `--force`
- **THEN** it exits 1, prints the recorded change and says to re-apply it after `--force`

#### Scenario: Forced update
- **WHEN** the same update runs with `--force`
- **THEN** the folder matches upstream, `localChanges` is empty, and the discarded change is printed

### Requirement: License travels with the content
When the subpath at the resolved commit has no license file (a file named `LICENSE`, `LICENCE` or
`COPYING`, with or without an extension, in any letter case), `vendor add` and `vendor update`
SHALL copy the upstream repository's root license file into the vendored folder under its own
name. They SHALL print the license file's name and first non-empty line, and warn when neither
the subpath nor the root has a license file.

#### Scenario: License only at the upstream root
- **WHEN** the upstream skill folder has no license file and the repository root has `LICENSE`
- **THEN** the vendored folder holds a copy of that `LICENSE`, and the output shows its first line

#### Scenario: No license anywhere
- **WHEN** neither the subpath nor the root has a license file
- **THEN** the files are still vendored and a warning says to check the license by hand

### Requirement: Dry run and stable bytes
Both commands SHALL accept `--dry-run`, which prints the same report and writes nothing. Text
files SHALL be written with LF line endings and binary files byte for byte, and
`vendor/vendor.json` SHALL be written as UTF-8 JSON with two-space indentation and a final
newline.

#### Scenario: Dry run
- **WHEN** `vendor update demo --commit v2 --dry-run` runs
- **THEN** the diff is printed, the output says nothing was changed, and no file differs afterwards
