# consumer-install Specification

## Purpose

`install` turns a consumer's manifest into generated copies of toolkit content in the places
each agent reads, without touching anything the consumer or OpenSpec owns.

## Requirements

### Requirement: Skills and roles go to each target
For each target, `install` SHALL copy every file of each selected skill (except dotfiles) and
each selected role brief: `agents` to `.agents/skills/<name>/` and `.agents/roles/<name>.md`,
`claude` to `.claude/skills/<name>/` and `.claude/agents/<name>.md`. It SHALL copy files and
never create symlinks.

#### Scenario: Fresh install with both targets
- **WHEN** the manifest selects skill `c4-architecture` and role `reviewer` with targets `agents` and `claude`
- **THEN** both skill folders and both role files exist with the toolkit's content plus their generated-file marker

### Requirement: Generated-file marker
Every generated text file SHALL carry one line naming agent-toolkit, the ref and the source path
and saying not to edit it, as a comment valid for its type: in markdown after the frontmatter if
there is one (else first), in `#`- or `//`-comment languages first or after a shebang. Files
whose type allows no comment (such as JSON and binaries) SHALL be left as they are; the lock marks them.

#### Scenario: Frontmatter stays first
- **WHEN** `SKILL.md` or a role brief is generated
- **THEN** it still starts with its unchanged frontmatter, and the marker is the first line after it

#### Scenario: Script with shebang
- **WHEN** a skill contains `scripts/run.py` starting with `#!/usr/bin/env python3`
- **THEN** the shebang stays the first line and the marker is the second

### Requirement: Managed AGENTS.md block
`install` SHALL write the selected fragments, `core` first, between
`<!-- agent-toolkit:begin ref=<ref> -->` and `<!-- agent-toolkit:end -->` in `AGENTS.md`,
leaving every byte outside the markers unchanged. Without `AGENTS.md` it SHALL create one from
the toolkit's consumer template; without markers it SHALL append the block. Duplicate or
unbalanced markers SHALL be an error.

#### Scenario: Repo section preserved
- **WHEN** `AGENTS.md` has repo-specific text above and below the markers
- **THEN** after `install` that text is byte-for-byte unchanged

#### Scenario: CRLF AGENTS.md
- **WHEN** `AGENTS.md` uses CRLF line endings
- **THEN** the block is written with CRLF too

### Requirement: CLAUDE.md imports AGENTS.md
With the `claude` target, `install` SHALL ensure `CLAUDE.md` has a line `@AGENTS.md`: creating
the file when missing or blank. When it has other content and no import, `install` SHALL stop
with exit 2 unless `--migrate-claude-md` (move the content into `AGENTS.md` above the managed
block, then make `CLAUDE.md` the import) or `--keep-claude-md` (add the import line first) is given.

#### Scenario: Existing CLAUDE.md
- **WHEN** `CLAUDE.md` has project instructions and neither flag is given
- **THEN** `install` changes nothing and explains both flags

#### Scenario: Migrate
- **WHEN** `--migrate-claude-md` is given
- **THEN** the old `CLAUDE.md` content appears in `AGENTS.md` outside the managed block and `CLAUDE.md` is `@AGENTS.md`

### Requirement: OpenSpec content is never touched
`install` SHALL never write, overwrite or remove a skill folder whose `SKILL.md` has
`metadata.author: openspec` or whose name starts with `openspec`, nor any dotfile it did not
generate, such as `.agents/skills/.openspec-target`.

#### Scenario: Install, re-install, upgrade and removal
- **WHEN** a consumer has OpenSpec skills in `.claude/skills/` and `.agents/skills/` and a `.openspec-target` file
- **THEN** after each of those operations every byte of them is unchanged

### Requirement: Unmanaged copies are not overwritten
When a file `install` would write already exists, is not in the lock and differs from the
generated content, `install` SHALL stop with exit 1 naming it, unless `--adopt <name>` names its
skill or role; then it SHALL print the differences, replace that item's folder or file, and lock it.

#### Scenario: Hand copy of a skill
- **WHEN** `.claude/skills/c4-architecture/` is a hand copy that differs from the toolkit's
- **THEN** `install` refuses and suggests `--adopt c4-architecture`

### Requirement: Removal of deselected items
`install` SHALL delete files listed in the previous lock that it no longer generates, and only
those, then remove the folders left empty under the removed skills. A listed file whose content
no longer matches its locked hash SHALL not be deleted: `install` stops with exit 1 and names it.
The one exception to both rules is the folder of an adopted skill (see "Adopting removes only an
adopted skill's extra files").

#### Scenario: Skill deselected
- **WHEN** a skill is removed from the manifest and `install` runs
- **THEN** its generated folders are gone and no other file changed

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

### Requirement: MCP servers are merged into .mcp.json
With the `claude` target, `install` SHALL write each selected MCP server's entry into the
`mcpServers` object of `.mcp.json` at the repository root, creating the file when it is missing.
It SHALL keep every other server and key, keep the file's line-ending style, and leave the file
untouched when nothing changes.

#### Scenario: Existing consumer servers
- **WHEN** `.mcp.json` already has a server `local-db` and the manifest selects `github`
- **THEN** after `install` the file has both servers, and `local-db` is unchanged

#### Scenario: Unparseable file
- **WHEN** `.mcp.json` is not valid JSON
- **THEN** `install` stops, changes nothing, and says to fix `.mcp.json` by hand

### Requirement: Only owned MCP entries are changed
`install` SHALL treat an `mcpServers` entry as its own only when the lock records it. It SHALL
refuse, changing nothing, to overwrite an entry with a selected name that it does not own and
that differs, unless `--adopt <name>` is given (the differences are shown first). An identical
entry SHALL be taken over silently.

#### Scenario: Name taken by the consumer
- **WHEN** `.mcp.json` has the consumer's own `github` entry, different from the toolkit's
- **THEN** `install` stops and suggests `install --adopt github`

### Requirement: Owned MCP entries are updated and removed safely
`install` SHALL update an owned entry whose hash still matches the lock, and remove an owned
entry that is no longer selected. It SHALL refuse to update or remove an owned entry edited by
hand. When the last entry goes and the file holds nothing else, the file SHALL be removed.

#### Scenario: Deselected server
- **WHEN** a server installed earlier is removed from the manifest
- **THEN** `install` removes its entry, keeps the consumer's servers, and drops it from the lock

#### Scenario: Hand-edited entry
- **WHEN** an owned entry was edited in `.mcp.json` and `install` would change or remove it
- **THEN** `install` stops, changes nothing, and names the server

### Requirement: Migrated headings sit below the migrated section
When `--migrate-claude-md` moves content into `AGENTS.md`, `install` SHALL drop a level-1 heading
on the content's first non-blank line unless nothing else follows it, and move the remaining
headings down so that none is above `###` and none below `######`. Lines inside fenced code
blocks SHALL be left as they are.

#### Scenario: Title, sections and a code block
- **WHEN** `CLAUDE.md` is `# My app`, then `## Rules` with a rule, then a fenced shell block containing `# install deps`, and `--migrate-claude-md` is given
- **THEN** `AGENTS.md` has `## Migrated from CLAUDE.md` followed by `### Rules` and the rule, no `# My app`, and the fenced block unchanged

#### Scenario: Several level-1 headings
- **WHEN** `CLAUDE.md` is `# My app`, then `# Setup` with a rule, and `--migrate-claude-md` is given
- **THEN** the migrated section holds `### Setup` and the rule, and no `# My app`

#### Scenario: Only a title
- **WHEN** `CLAUDE.md` is only `# My app` and `--migrate-claude-md` is given
- **THEN** the migrated section holds `### My app`

### Requirement: Adopting removes only an adopted skill's extra files
For each selected skill named with `--adopt`, `install` SHALL remove the files in that skill's folder that it
does not generate, except dotfiles, in the skill root of each of the manifest's targets. `--adopt` SHALL NOT
cause any other file to be removed: not in a skill folder that has the name of an adopted role or MCP server,
and not in a skill root that is not a target.

#### Scenario: Role with the name of the consumer's own skill
- **WHEN** a consumer has its own skill `.claude/skills/reviewer/` and a hand copy of the role `reviewer`, and
  runs `install --adopt reviewer`
- **THEN** the role is replaced and every file of the skill is unchanged

#### Scenario: MCP server with the name of the consumer's own skill
- **WHEN** a consumer has its own skill `.claude/skills/github/` and its own `github` entry in `.mcp.json`, and
  runs `install --adopt github`
- **THEN** the entry is replaced and every file of the skill is unchanged

#### Scenario: Extra file in an adopted skill
- **WHEN** a hand copy of a selected skill has a file the toolkit's skill does not have, and that skill is adopted
- **THEN** the extra file is removed

#### Scenario: Skill root that is not a target
- **WHEN** the only target is `agents`, `.claude/skills/c4-architecture/` is a hand copy, and
  `install --adopt c4-architecture` runs
- **THEN** every file in `.claude/skills/c4-architecture/` is unchanged

#### Scenario: Edited file of a deselected skill with the name of an adopted role
- **WHEN** a skill `reviewer` that `install` wrote is edited by hand and deselected, and
  `install --adopt reviewer` runs for the role `reviewer`
- **THEN** `install` stops with exit 1, names the edited file and changes nothing

#### Scenario: Edited file in a dropped target
- **WHEN** a file `install` wrote for a selected skill or role is edited by hand, its target is dropped, and
  `install --adopt` names that skill or role
- **THEN** `install` stops with exit 1, names the edited file and changes nothing

### Requirement: Nothing is changed through a link
`install` and `upgrade` SHALL refuse, with exit code 2 and changing nothing, when a managed place is a
symbolic link or Windows junction, or lies below one in the repository, wherever it leads. The message SHALL
name every link found, by its path in the repository, and say to replace it with a real file or folder. No
link SHALL be followed to find this out, and the toolkit copy the user started SHALL refuse before it hands
over.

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
The managed places SHALL be `AGENTS.md`; with the `claude` target, `CLAUDE.md` and `.mcp.json`; for each
target, the file of each selected role and the folder of each selected skill, with everything in it; for an
adopted item, the skill folder of that name in every skill root, whatever the targets; and what the lock
records, with the `SKILL.md` of each skill folder it names. Links in other places SHALL be left alone.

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
