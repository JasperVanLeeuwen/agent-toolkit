# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
