# Spec Delta

## ADDED Requirements

### Requirement: Nothing is changed through a link
`install` and `upgrade` SHALL refuse, with exit code 2 and changing nothing, when a managed place is a symbolic
link or Windows junction, or lies below one in the repository, wherever it leads. The message SHALL name every
link found, by its path in the repository, and say to replace it with a real file or folder. No link SHALL be followed to find this out, and
the toolkit copy the user started SHALL refuse before it hands over.

#### Scenario: Linked folder
- **WHEN** `.claude` is a link to a folder outside the repository and `install` runs with the `claude` target
- **THEN** the exit code is 2, the message names `.claude`, and nothing was written on either side of the link

#### Scenario: Adopted skill with a link inside
- **WHEN** `.claude/skills/tdd/references` links to a folder with someone's files and `install --adopt tdd` runs
- **THEN** the exit code is 2 and those files still exist

#### Scenario: Deselected skill behind a link
- **WHEN** `.claude/skills` became a link after an install, and a skill is deselected
- **THEN** `install` refuses and removes nothing

#### Scenario: Linked AGENTS.md
- **WHEN** `AGENTS.md` is a link, to an existing file or to nothing
- **THEN** `install` refuses, and neither changes nor creates the file it leads to

#### Scenario: Older pinned release
- **WHEN** the pinned release does not have this rule and the started copy does
- **THEN** a linked `.claude` is refused and the pinned release is not started

#### Scenario: Link appears while a question waits
- **WHEN** a managed folder becomes a link while a question waits, and the person then answers
- **THEN** the command refuses and writes nothing

### Requirement: Only managed places must be free of links
The managed places SHALL be `AGENTS.md`; with the `claude` target, `CLAUDE.md` and `.mcp.json`; for each target,
the file of each selected role and the folder of each selected skill, with everything in it; for an adopted
item, the skill folder of that name in every skill root, whatever the targets; and what the lock records, with the `SKILL.md` of each
skill folder it names. Links in other places SHALL be left alone.

#### Scenario: Adopted skill outside the targets
- **WHEN** the only target is `agents`, `.claude/skills/tdd` links to a folder with someone's files, and
  `install --adopt tdd` runs
- **THEN** the exit code is 2, and the link and those files still exist

#### Scenario: Linked SKILL.md in a folder only the lock names
- **WHEN** the lock lists `.claude/skills/old/notes.md` and `.claude/skills/old/SKILL.md` is a link
- **THEN** `install` refuses and does not open what the link leads to

#### Scenario: The consumer's own links
- **WHEN** `.claude/skills/my-skill` is a link and no selected or locked item has that name
- **THEN** `install` succeeds and the link is unchanged

#### Scenario: CLAUDE.md linked without the claude target
- **WHEN** the only target is `agents` and `CLAUDE.md` is a link to `AGENTS.md`
- **THEN** `install` succeeds and the link is unchanged
