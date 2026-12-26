# consumer-init Specification

## Purpose

Gives a consumer repo its first manifest in one command, from the template of the toolkit
release that runs it, so adoption never starts from a hand-typed file.

## Requirements

### Requirement: init writes a starting manifest
`agent-toolkit init` SHALL write `.agents/toolkit.json` in the working folder, or the file given
with `--manifest`, as a copy of the running toolkit's `templates/consumer/toolkit.json`, creating
missing folders. It SHALL print the path it wrote, the pinned ref, and the `install` command to
run next. It SHALL write nothing else, and SHALL need neither git nor the network.

#### Scenario: Fresh repo
- **WHEN** a user runs `init` in a repo with no `.agents/toolkit.json`
- **THEN** `.agents/toolkit.json` exists with the template's source, ref and selections
- **AND** the output names the file, its ref, and the `install` command
- **AND** the exit code is 0

#### Scenario: Only the manifest is written
- **WHEN** `init` succeeds
- **THEN** no file other than the manifest has been created or changed

### Requirement: init overrides source and ref
`init` SHALL accept `--source <url-or-path>` and `--ref <ref>`, and SHALL write the given values
in place of the template's. Each value must be a non-empty string. A blank value SHALL be a
usage error, and in that case nothing is written.

#### Scenario: Pin a branch of a fork
- **WHEN** a user runs `init --source https://example.invalid/fork.git --ref main`
- **THEN** the written manifest has that source and `"ref": "main"`, and the template's selections

#### Scenario: Blank ref
- **WHEN** a user runs `init --ref ""`
- **THEN** the exit code is 2 and no manifest is written

### Requirement: init never overwrites a manifest
When the manifest file already exists, `init` SHALL exit with code 2 and SHALL leave that file
unchanged. The message SHALL point to `upgrade` for moving the pin.

#### Scenario: Manifest exists
- **WHEN** a user runs `init` where `.agents/toolkit.json` already exists
- **THEN** the exit code is 2, the message names the file and `upgrade`
- **AND** the file is byte-for-byte unchanged

### Requirement: init output loads as a manifest
Every manifest `init` writes SHALL load as a valid consumer manifest, so `install` can run on it
straight away.

#### Scenario: Install after init
- **WHEN** a user runs `init --source <local toolkit repo> --ref <its tag>` and then `install`
- **THEN** `install` succeeds and installs the template's selections

### Requirement: init says when a source needs approval
When `--source` names a source other than the template's, `init` SHALL say that `install` runs its code
only once it is approved, and how to approve it, whether or not it is approved already. For a source
that can never be approved it SHALL say that instead. It SHALL still need neither git nor the network.

#### Scenario: Fork
- **WHEN** a user runs `init --source https://example.org/fork.git`
- **THEN** the manifest is written, the exit code is 0, and the output holds the approval command

#### Scenario: Folder inside the repository
- **WHEN** a user runs `init --source ./tools/toolkit`
- **THEN** the output says that such a source is refused and holds no approval command

#### Scenario: Default source
- **WHEN** a user runs `init` without `--source`
- **THEN** the output does not mention approval

### Requirement: init does not write through a link
`init` SHALL refuse, with exit code 2 and writing nothing, when the manifest's path in the repository is a link
or lies below a linked folder.

#### Scenario: Linked .agents
- **WHEN** `.agents` is a link to an empty folder elsewhere and a user runs `init`
- **THEN** the exit code is 2, the message names `.agents`, and the folder is still empty

#### Scenario: Manifest that links to nothing
- **WHEN** `.agents/toolkit.json` is a link to a file that does not exist and a user runs `init`
- **THEN** the exit code is 2, the message names the link, and that file still does not exist
