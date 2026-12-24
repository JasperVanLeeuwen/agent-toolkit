# Spec Delta

## ADDED Requirements

### Requirement: Only approved sources are fetched and run
`check`, `install` and `upgrade` SHALL refuse a manifest source that the user has not approved, with
exit code 2, before any git command receives it and before any of its code runs. They SHALL change no
file.

#### Scenario: Branch names another toolkit
- **WHEN** a branch changes the source in the manifest and the lock to a repository the user has not
  approved, and `check` runs there
- **THEN** it exits 2 naming that source, nothing is fetched from it and none of its code runs

#### Scenario: Upgrade refused
- **WHEN** `upgrade v2.0.0` runs with an unapproved source
- **THEN** it exits 2 and the manifest is unchanged

### Requirement: The started copy's own source needs no approval
The toolkit SHALL accept without approval the source that the started copy's own manifest template
names, and the started copy's own folder.

#### Scenario: Official source
- **WHEN** a user starts a copy of an official release in a repository that pins the official source
- **THEN** `check` runs without any approval

#### Scenario: Trying a change from a local copy
- **WHEN** the manifest names the folder of the toolkit copy that is started
- **THEN** `install` runs without any approval

### Requirement: Approving a source
A source SHALL be approved when the user's global git configuration holds it as a value of
`agent-toolkit.approvedSource`. The value SHALL match exactly: URLs as text, folders as absolute
paths, ignoring case on Windows. The repository's own git configuration SHALL NOT approve a source.

#### Scenario: Approved once
- **WHEN** the user has run `git config --global --add agent-toolkit.approvedSource` with the
  manifest's source
- **THEN** `check`, `install` and `upgrade` accept it in every repository

#### Scenario: Almost the same address
- **WHEN** `https://example.org/toolkit.git` is approved and the manifest names
  `https://example.org/toolkit.git.evil.example/x`
- **THEN** it is refused

#### Scenario: Approved in the repository only
- **WHEN** only the repository's own git configuration holds the source
- **THEN** it is refused

### Requirement: Sources inside the consumer repository are refused
A source that is a folder inside the consumer repository SHALL be refused even when it is approved,
unless it is the started copy itself.

#### Scenario: Toolkit committed on the branch
- **WHEN** the manifest names `./tools/toolkit`
- **THEN** the command exits 2 and says that a source inside the repository cannot be approved

### Requirement: The refusal says how to go on
The refusal SHALL name the source, say that its code would run with the user's permissions, give the
command that approves it, and tell an agent to ask the person it works for. A source with characters
that a shell or terminal could act on SHALL be shown escaped and left out of the command.

#### Scenario: Ordinary address
- **WHEN** `https://example.org/fork.git` is refused
- **THEN** the message holds
  `git config --global --add agent-toolkit.approvedSource "https://example.org/fork.git"`

#### Scenario: Address with a command in it
- **WHEN** the source is `https://x.example/a" & calc & "`
- **THEN** the message holds the command with `<source>` in place of the address

### Requirement: A pinned release does not ask again
A release that was started by a handover SHALL accept the source that the started copy accepted.

#### Scenario: Fork with the original template
- **WHEN** the user approved a fork whose own template still names the original source
- **THEN** `check` hands over to the fork's release and that release completes
