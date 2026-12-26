# Spec Delta

## MODIFIED Requirements

### Requirement: Optional items are what the manifest leaves out
The optional items SHALL be the skills, instruction fragments, roles and MCP servers that the toolkit at the
pinned commit offers, the manifest does not select and the repository does not hold in the place it would be
installed, such as a hand copy. A link in that place, or above it in the repository, SHALL count as held, and
SHALL NOT be followed. The `core` fragment and OpenSpec skills SHALL never be among them, and MCP servers SHALL be only when the manifest has the `claude` target.

#### Scenario: New skill in a release
- **WHEN** the pinned toolkit has a skill `tdd` that the manifest does not list
- **THEN** `tdd` is an optional item, shown as a skill with the start of its description

#### Scenario: Hand copy
- **WHEN** the repository has a `.claude/skills/tdd` that the manifest does not select
- **THEN** `tdd` is not asked about or listed, and `--add tdd` still selects it, subject to `--adopt`

#### Scenario: Everything selected
- **WHEN** the manifest selects every item the toolkit offers
- **THEN** nothing is asked or listed

#### Scenario: Linked item
- **WHEN** `.claude/skills/tdd` or the `SKILL.md` in it is a link and the manifest does not select `tdd`
- **THEN** `tdd` is not asked about or listed, and nothing behind the link was read

### Requirement: Items are safe to print
Each item SHALL be shown with its kind, its name and a short description where the toolkit has one, without
control characters. A character that the output cannot encode SHALL be escaped and never fail the run. The
question and the list SHALL NOT hold sentences for an agent that come from the `ref`: a manifest with such a
`ref` is refused (see `consumer-manifest`).

#### Scenario: Pipe that lacks a character
- **WHEN** a description holds an arrow, the output is cp1252 and `upgrade` lists that item
- **THEN** the exit code is 0 and the arrow is shown escaped

#### Scenario: Ref that reads like an instruction
- **WHEN** a branch's manifest pins a ref with a sentence in it, such as a git search
- **THEN** the command exits 2 before any question or list

### Requirement: Stale answers are not written
When the questions are answered, and a consumer file that was read before them has changed or the manifest,
the lock or a place the toolkit manages is reached through a link, the command SHALL stop with a
nonzero exit code and write nothing.

#### Scenario: Manifest edited while a question waits
- **WHEN** the manifest is edited while a question waits and the person then answers
- **THEN** the command stops, says what changed, and the edit is still there
