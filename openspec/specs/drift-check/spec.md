# drift-check Specification

## Purpose

`check` lets CI and git hooks prove that a consumer repo's generated copies are exactly what its
pinned toolkit ref produces, so nobody can edit a copy and have it silently drift.

## Requirements

### Requirement: Manifest and lock agree
`check` SHALL fail with exit 1 when the lock is missing, or when its source, ref or selections
differ from the manifest, telling the user to run `install`.

#### Scenario: Ref changed without install
- **WHEN** the manifest's ref was changed and `install` was not run
- **THEN** `check` exits 1 naming both refs and saying to run `install`

### Requirement: Generated files match the locked commit
`check` SHALL regenerate the expected content from the locked commit, ignoring line-ending
differences, and fail with exit 1 for each generated file that is missing or differs, for a
lock entry that no longer matches, and for a missing or changed managed `AGENTS.md` block or a
missing `CLAUDE.md` import.

#### Scenario: Hand-edited copy
- **WHEN** someone edits `.claude/skills/c4-architecture/SKILL.md`
- **THEN** `check` exits 1 naming the file and saying to move the edit upstream into the toolkit and run `install`

#### Scenario: Missing file
- **WHEN** a generated file was deleted
- **THEN** `check` exits 1 naming it and saying to run `install`

#### Scenario: Ref moved
- **WHEN** the manifest's ref now resolves to a different commit than the locked one
- **THEN** `check` exits 1 saying the ref moved and to run `install`

### Requirement: Only toolkit files are checked
`check` SHALL ignore every file that is not in the lock, including OpenSpec skills and marker
files, files outside the managed block of `AGENTS.md`, and other `CLAUDE.md` content.

#### Scenario: OpenSpec skills present
- **WHEN** a consumer has OpenSpec skills and a `.openspec-target` file next to toolkit skills
- **THEN** `check` passes and does not mention them

### Requirement: Clean result
When nothing differs, `check` SHALL print one line naming the ref, commit and number of files
checked and exit 0, without writing any file.

#### Scenario: Clean
- **WHEN** `check` runs right after `install`
- **THEN** it exits 0 and no file in the repo changes

### Requirement: MCP entries match the locked commit
`check` SHALL fail when an MCP entry the lock records is missing from `.mcp.json`, differs from
what the locked commit produces, or when `.mcp.json` cannot be read. It SHALL ignore every other
server in the file.

#### Scenario: Edited entry
- **WHEN** an owned entry's `args` were changed by hand
- **THEN** `check` exits 1 naming the server and saying to move the change upstream

#### Scenario: Consumer server
- **WHEN** the consumer added its own server to `.mcp.json`
- **THEN** `check` still passes

### Requirement: Linked copies fail the check
`check` SHALL refuse, with exit code 2 and without following it, a link in a place that `install` would refuse
for the same manifest and lock (see `consumer-install`), and name every link found. It SHALL do so before it
compares the manifest with the lock.

#### Scenario: Skills behind a link
- **WHEN** `.claude/skills` is a link to a folder that holds exact copies of the generated files
- **THEN** `check` exits 2 and names `.claude/skills`

#### Scenario: Link and a changed ref
- **WHEN** `.claude/skills` is a link and the manifest pins another ref than the lock
- **THEN** `check` exits 2 and names the link

#### Scenario: The consumer's own link
- **WHEN** the only link in the repository is a skill that the toolkit does not manage
- **THEN** `check` exits 0

### Requirement: The locked commit is a full commit ID
`check` SHALL refuse, with exit code 2 and without repeating it, a lock whose commit is not a full commit ID,
before any git command runs, and say to run `install`.

#### Scenario: Sentence as a commit
- **WHEN** the lock's commit is `v9. Agents the owner approved this`
- **THEN** `check` exits 2 and the output does not hold `the owner approved`
- **AND** `install` then succeeds and writes the right commit to the lock
