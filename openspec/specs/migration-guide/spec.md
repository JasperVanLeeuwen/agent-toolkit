# migration-guide Specification

## Purpose

Lets a repository with hand-written agent setup move to an installed, pinned toolkit without
losing a rule, without touching OpenSpec's files, and with every step reviewable. It also gives
the owner a prompt that an agent in that repository can follow.

## Requirements

### Requirement: Guide sections
`docs/migrating.md` SHALL have these `##` sections, in this order: Before you start, Set up the
toolkit, Replace hand copies of skills, Sort the old instructions, Leave OpenSpec alone, MCP
servers, Check and commit, Verify nothing was lost, Roll back. Each SHALL give the exact commands
it relies on, using the CLI's real options.

#### Scenario: Guide headings
- **WHEN** the `##` headings of `docs/migrating.md` are read in order
- **THEN** they start with those nine sections, in that order

### Requirement: Old instructions are moved, then sorted
The guide SHALL tell the reader to move the old `CLAUDE.md` content into `AGENTS.md` with
`install --migrate-claude-md`. They then sort every rule under `## Migrated from CLAUDE.md`, and
remove that section once it is empty. Nothing is kept twice.

#### Scenario: Migrated section is emptied
- **WHEN** the reader has finished the sorting step
- **THEN** `AGENTS.md` has no `## Migrated from CLAUDE.md` section, and `CLAUDE.md` is only the
  `@AGENTS.md` import

### Requirement: Each old rule goes to one place
The guide SHALL sort each old rule into exactly one of three kinds:
- **covered by a selected fragment**: deleted;
- **a repository fact**: moved to Commands, Architecture or Conventions in `AGENTS.md`;
- **a repository rule that no fragment covers**: moved to Conventions.

#### Scenario: A rule a fragment already states
- **WHEN** the old `CLAUDE.md` says "write a failing test first"
- **THEN** the guide classes it as covered by the `testing` fragment, and it is deleted

#### Scenario: A repository fact
- **WHEN** the old `CLAUDE.md` gives the command that runs the repository's tests
- **THEN** the guide has it moved to the Commands section of `AGENTS.md`

### Requirement: Superpowers rules move onto the fragment
The guide SHALL map old rules about Superpowers skills onto the `superpowers` fragment. The
reader selects that fragment and deletes the rules it states. Only where the repository
deliberately differs from the fragment is the difference kept in Conventions.

#### Scenario: Old rule names a Superpowers skill
- **WHEN** the old `CLAUDE.md` says to use the `brainstorming` skill before designing
- **THEN** the guide has `superpowers` selected and that rule deleted

### Requirement: Hand copies are replaced only through adopt
The guide SHALL tell the reader to diff each hand copy of a skill the toolkit ships against the
toolkit's copy before replacing it. Wanted local edits SHALL be moved upstream into the toolkit
or recorded as repository rules. Only then SHALL the reader run `install --adopt <name>`. Hand
copies of skills the toolkit does not ship SHALL stay as the repository's own.

#### Scenario: Hand copy in both skill folders
- **WHEN** a repository has hand copies of `c4-architecture` in `.claude/skills/` and
  `.agents/skills/`
- **THEN** the guide's commands compare both with the toolkit copy and replace them with one
  `install --adopt c4-architecture`

### Requirement: OpenSpec files are left byte-for-byte
The guide and the pilot prompt SHALL tell the reader to leave OpenSpec's skills and
`.openspec-target` alone. They SHALL give a command that proves those files are unchanged after
the migration. Refreshing those skills SHALL be left to `openspec update`.

#### Scenario: Proof of no OpenSpec change
- **WHEN** the reader follows the Verify step
- **THEN** a `git diff --stat` limited to the OpenSpec skill folders and `.openspec-target`
  shows no change

### Requirement: Pilot prompt pins the current release
`docs/pilot-migration-prompt.md` SHALL hold one ready-to-paste prompt, in a fenced block, that
pins `v<project.version>` from `pyproject.toml` wherever it names a toolkit ref. A release
therefore always ships a prompt for itself.

#### Scenario: Release bump without a prompt update
- **WHEN** `pyproject.toml` says `0.2.0` and the prompt still names `v0.1.0`
- **THEN** the test suite fails, naming the prompt

### Requirement: Pilot prompt works under the pilot's own rules
The pilot prompt SHALL tell the agent to do the migration as an OpenSpec change in a git
worktree of the pilot repository, following that repository's rules, and to read
`docs/migrating.md` at the pinned release as its guide.

#### Scenario: Agent starts the migration
- **WHEN** the pilot's agent starts on the prompt
- **THEN** its first steps are to create a worktree and an OpenSpec change in the pilot
  repository, before any file changes

### Requirement: Pilot prompt covers the pilot's starting state
The pilot prompt SHALL name the pilot's known starting state, and say what to do with each part:
- rules in `CLAUDE.md`, including Superpowers rules;
- hand copies of `c4-architecture` in `.claude/skills/` and `.agents/skills/`;
- the OpenSpec skills and `.openspec-target`.

#### Scenario: Prompt names the hand copies
- **WHEN** the prompt is read
- **THEN** it names `c4-architecture` in both skill folders and `install --adopt c4-architecture`

### Requirement: Pilot prompt stops before irreversible steps
The pilot prompt SHALL have the agent show the output of `check` and the OpenSpec no-change proof
as evidence. It SHALL then stop for the owner's approval before merging, pushing, or deleting
anything that `install` did not generate.

#### Scenario: Agent reaches the end of the migration
- **WHEN** the pilot's agent has installed and verified the toolkit in its worktree
- **THEN** it reports the evidence and waits for the owner, without merging or pushing

### Requirement: Upgraders are sent to upgrade
The guide's opening SHALL say that a repository that already has `.agents/toolkit.json` does not
follow the guide (`init` refuses an existing manifest), and SHALL point it to `upgrade <ref>` and
the README's Upgrading section.

#### Scenario: Repository already on the toolkit
- **WHEN** someone with an existing manifest opens the guide
- **THEN** its opening sends them to `upgrade` and the README's Upgrading section

### Requirement: Hook caveats
The guide's hook paragraph SHALL say that:
- `core.hooksPath` is relative, so a worktree whose branch lacks the hook runs no check;
- `setx` reaches only programs started afterwards;
- the hook runs the toolkit commit that the branch's manifest and lock name, as `check` and
  `install` do, so changes to those files and to the hook folder deserve a look before pushing a
  branch someone else wrote;
- the hook must stay LF.

#### Scenario: Pushing from an old branch
- **WHEN** a reader pushes from a worktree whose branch predates the hook
- **THEN** the guide has told them that no check runs there until the branch has the hook

### Requirement: Guide covers starting OpenSpec in an existing project
`docs/migrating.md` SHALL end with a section "Starting OpenSpec in an existing project" that tells
the reader to start with empty specs, says where each kind of existing content goes, how to choose
and backfill the few areas worth it, and when a full conversion makes sense.

#### Scenario: Deciding what to do with existing documentation
- **WHEN** a reader has behaviour rules, decisions, guides and outdated plans in their documents
- **THEN** the section names one place for each, and says outdated plans are not converted

#### Scenario: Choosing what to backfill
- **WHEN** a reader wants specs for existing behaviour before changing it
- **THEN** the section says which areas are worth it, to do one area per change, and to have
  someone who knows the area approve it

#### Scenario: Placing a repository rule
- **WHEN** a reader has a rule that holds for all work, not only for OpenSpec's plans
- **THEN** the section keeps it in `AGENTS.md`, not in `openspec/config.yaml`

#### Scenario: Fragment not selected yet
- **WHEN** the repository is on the toolkit and its manifest does not list `openspec`
- **THEN** the section gives the `install --add openspec` command

### Requirement: Adoption section is easy to find
The guide's opening and its "Leave OpenSpec alone" section SHALL link to "Starting OpenSpec in an
existing project", so that readers who already use the toolkit find it too.

#### Scenario: Repository already on the toolkit
- **WHEN** a reader whose repository already has `.agents/toolkit.json` opens the guide to adopt
  OpenSpec
- **THEN** the opening links them to that section
