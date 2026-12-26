# optional-items Specification

## Purpose

Makes sure a consumer hears about toolkit items it does not use, and lets a person choose them while
installing or upgrading, without anything being selected for them.

## Requirements

### Requirement: Optional items are what the manifest leaves out
The optional items SHALL be the skills, instruction fragments, roles and MCP servers that the toolkit at the
pinned commit offers, the manifest does not select and the repository does not hold in the place it would be
installed, such as a hand copy. A link in that place, or above it in the repository, SHALL count as held, and
SHALL NOT be followed. The `core` fragment and OpenSpec skills SHALL never be among them, and MCP servers
SHALL be only when the manifest has the `claude` target.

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

### Requirement: A person in a terminal is asked
`install` and `upgrade` SHALL ask yes or no for each optional item when standard input and output are both a
terminal and the lock is missing or records another commit than the one being installed. No answer SHALL mean
no. The toolkit copy the user started SHALL ask, before it hands over. Ending the input or interrupting a
question SHALL stop the command with a nonzero exit code and change nothing.

#### Scenario: Yes to one item
- **WHEN** a person runs `upgrade v1.1.0` in a terminal, answers `y` for `tdd` and presses Enter for the rest
- **THEN** the manifest selects `tdd` and pins `v1.1.0`, `tdd` is installed, and `check` exits 0
- **AND** no other item was added

#### Scenario: Interrupted question
- **WHEN** the person presses Ctrl+C at a question
- **THEN** the exit code is nonzero and no file has changed

#### Scenario: Same commit again
- **WHEN** `install` runs again with the commit the lock records
- **THEN** it asks nothing

### Requirement: Without a terminal the items are listed
When it cannot ask, or in a dry run, a run that would otherwise ask SHALL list the optional items and SHALL
NOT wait for input. The list SHALL tell an agent to ask the person it works for which items to add and not to
choose itself, and SHALL say how to add one. The list SHALL be printed once in a run.

#### Scenario: An agent upgrades
- **WHEN** an agent runs `upgrade v1.1.0` with no terminal and `tdd` is not selected
- **THEN** the upgrade completes without `tdd`, and the output names `tdd`, `--add tdd` and says to ask the person

### Requirement: An older started copy still gives the list
When the started toolkit copy is older than this feature, the pinned code SHALL print the list and SHALL ask
nothing. The list SHALL then name the manifest, and not `--add`, as the way to add an item.

#### Scenario: Started from an older copy
- **WHEN** a copy without this feature hands over to a release that has it
- **THEN** the output lists the optional items and says to add them to the manifest and run `install`

### Requirement: Stale answers are not written
When the questions are answered, and a consumer file that was read before them has changed or the manifest,
the lock or a place the toolkit manages is reached through a link, the command SHALL stop with a nonzero exit
code and write nothing.

#### Scenario: Manifest edited while a question waits
- **WHEN** the manifest is edited while a question waits and the person then answers
- **THEN** the command stops, says what changed, and the edit is still there

### Requirement: Items are safe to print
Each item SHALL be shown with its kind, its name and a short description where the toolkit has one, without
control characters. What an item needs SHALL be shown under the same rules. A character that the output cannot
encode SHALL be escaped and never fail the run. The question and the list SHALL NOT hold sentences for an agent
that come from the `ref`: a manifest with such a `ref` is refused (see `consumer-manifest`).

#### Scenario: Pipe that lacks a character
- **WHEN** a description holds an arrow, the output is cp1252 and `upgrade` lists that item
- **THEN** the exit code is 0 and the arrow is shown escaped

#### Scenario: Ref that reads like an instruction
- **WHEN** a branch's manifest pins a ref with a sentence in it, such as a git search
- **THEN** the command exits 2 before any question or list

### Requirement: --add selects an item
`install` and `upgrade` SHALL accept `--add NAME`, more than once, which adds the item to its list in the
manifest and installs it in the same run, also when the lock already records the commit. An item given with
`--add` SHALL NOT be asked about. A name that is already selected SHALL change nothing. A name the toolkit does
not offer, or offers in more than one kind, SHALL be a usage error that changes nothing.

#### Scenario: Add later
- **WHEN** a consumer that declined `tdd` runs `install --add tdd`
- **THEN** the manifest selects `tdd` and its files are installed

#### Scenario: Unknown name
- **WHEN** the user runs `install --add nope`
- **THEN** the exit code is 2, the message names `nope`, and no file has changed

#### Scenario: Pinned release does not know --add
- **WHEN** the pinned release is older than this feature and has a skill `tdd`
- **THEN** `install --add tdd` still selects and installs `tdd`

### Requirement: Added items keep the manifest intact
Adding an item SHALL change only the list it belongs to, creating the list when it is missing. The other keys,
their order, the layout and the line endings SHALL stay as they were. When the file cannot be edited in place it
SHALL be written with two-space indents and the output SHALL say so. When the install refuses or fails, or the
run is a dry run, the manifest SHALL be left byte-for-byte as it was.

#### Scenario: List over several lines
- **WHEN** a CRLF manifest lists its skills over several lines and `tdd` is added
- **THEN** only the `skills` list differs from the old file, and line endings are still CRLF

#### Scenario: Install refuses
- **WHEN** a person accepts `tdd` and a hand copy of `tdd` makes the install refuse
- **THEN** the manifest is unchanged and the refusal names `--adopt tdd`

### Requirement: An offer says what the item needs
When a skill declares what it needs in the `compatibility` field of its frontmatter, a question about it and a list
that holds it SHALL show that text whole, up to 500 characters, under the item. An item without it SHALL be shown
without such a line.

#### Scenario: Skill that needs a program, no terminal
- **WHEN** `tdd` declares that it needs a program, with a link after the first sentence, and an agent runs
  `upgrade v1.1.0`
- **THEN** the list shows the whole text under `tdd`, link included

#### Scenario: Skill that needs a program, in a terminal
- **WHEN** a person is asked about that skill
- **THEN** the same text is shown before the question, and Enter still means no

#### Scenario: Text with control characters
- **WHEN** the text holds a terminal code and line breaks
- **THEN** it is shown on one line with the code escaped

#### Scenario: Unusable value
- **WHEN** the field is not a string, or is empty
- **THEN** the item is offered without that line and the run does not fail

### Requirement: Agents read an item before they advise on it
The list SHALL tell an agent to pass on what each item does and needs, and to read an item before it advises for
or against it. It SHALL give the folder of the toolkit version the offer was made from, once, and the path of
each listed item in it. A folder name from the repository SHALL NOT be part of it.

#### Scenario: Agent wants to advise against an item
- **WHEN** an agent upgrades without a terminal and `tdd` is listed
- **THEN** the output holds the path of an existing file with the pinned version of `tdd`, and says to read it first

#### Scenario: Person in a terminal
- **WHEN** a person is asked about `tdd` in a terminal
- **THEN** the output holds no text for agents

### Requirement: New needs of a selected skill are told once
When `install` or `upgrade` succeeds or is a dry run, and a selected skill declares needs that the repository's
copies for the manifest's targets do not declare in the same words, the output SHALL show them and, without a
terminal, tell an agent to pass them on. A skill the person chose at a question in the same run SHALL be left
out. It SHALL never ask anything or change the exit code.

#### Scenario: Upgrade of a repository that uses the skill
- **WHEN** the manifest selects `tdd` and a release adds needs to it
- **THEN** `upgrade` to that release shows them after the install

#### Scenario: Nothing new
- **WHEN** `install` runs again, or an upgrade leaves the needs as they were
- **THEN** they are not shown

#### Scenario: Added by name
- **WHEN** a user runs `install --add tdd`
- **THEN** the output shows what `tdd` needs
