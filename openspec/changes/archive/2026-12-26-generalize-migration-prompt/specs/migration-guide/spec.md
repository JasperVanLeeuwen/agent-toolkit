# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Pilot prompt pins the current release`
- TO: `### Requirement: Migration prompt pins the current release`
- FROM: `### Requirement: Pilot prompt stops before irreversible steps`
- TO: `### Requirement: Migration prompt stops before irreversible steps`

## MODIFIED Requirements

### Requirement: OpenSpec files are left byte-for-byte
The guide and the migration prompt SHALL tell the reader to leave OpenSpec's skills and
`.openspec-target` alone. The guide SHALL give a command that proves those files are unchanged after
the migration, and the prompt SHALL ask for its output. Refreshing those skills SHALL be left to
`openspec update`.

#### Scenario: Proof of no OpenSpec change
- **WHEN** the reader follows the Verify step
- **THEN** a `git diff --stat` limited to the OpenSpec skill folders and `.openspec-target`
  shows no change

### Requirement: Migration prompt pins the current release
`docs/migration-prompt.md` SHALL hold one ready-to-paste prompt, in a fenced block, that
pins `v<project.version>` from `pyproject.toml` wherever it names a toolkit ref. A release
therefore always ships a prompt for itself.

#### Scenario: Release bump without a prompt update
- **WHEN** `pyproject.toml` says `0.2.0` and the prompt still names `v0.1.0`
- **THEN** the test suite fails, naming the prompt

### Requirement: Migration prompt stops before irreversible steps
The migration prompt SHALL have the agent stop for the owner's approval of the plan, which holds its questions
about optional items and the pre-push hook, before it changes files. At
the end it SHALL have the agent show the output of `check`, where each old rule went and, where the repository
has OpenSpec's files, the no-change proof. It SHALL then stop for the owner's approval before merging, pushing,
or deleting anything that `install` did not generate, except what the approved plan replaces.

#### Scenario: Agent reaches the end of the migration
- **WHEN** the agent has installed and verified the toolkit in its worktree
- **THEN** it reports the evidence and waits for the owner, without merging or pushing

## REMOVED Requirements

### Requirement: Pilot prompt works under the pilot's own rules
**Reason**: the prompt no longer serves one repository, and not every repository uses OpenSpec.
**Migration**: replaced by "Migration prompt works under the repository's own rules".

### Requirement: Pilot prompt covers the pilot's starting state
**Reason**: the pilot's migration is done; the prompt no longer names one starting state.
**Migration**: replaced by "Migration prompt finds the starting state".

## ADDED Requirements

### Requirement: Migration prompt works under the repository's own rules
The migration prompt SHALL tell the agent to follow the rules of the repository it runs in, to work in a git
worktree, and to read `docs/migrating.md` at the pinned release as its guide. The plan SHALL be an OpenSpec
change where the repository uses OpenSpec, and a written plan shown to the owner elsewhere.

#### Scenario: Repository with OpenSpec
- **WHEN** the agent starts on the prompt in a repository that uses OpenSpec
- **THEN** its first steps are to create a worktree and an OpenSpec change, before any file changes

#### Scenario: Repository without OpenSpec
- **WHEN** the repository has no `openspec/` folder
- **THEN** the prompt has the agent write the plan down and show it, and does not have it set OpenSpec up

### Requirement: Migration prompt finds the starting state
The migration prompt SHALL NOT assume what a repository holds. It SHALL have the agent take the guide's
inventory, and SHALL say what to do with old rules, hand copies, links, OpenSpec's files and an existing
manifest.

#### Scenario: Old rules
- **WHEN** `CLAUDE.md` or `AGENTS.md` holds rules, Superpowers rules included
- **THEN** the prompt has the agent sort them as the guide says, by hand where `CLAUDE.md` has both content and an
  `@AGENTS.md` line, because `install` leaves that file alone

#### Scenario: Links
- **WHEN** a place the toolkit manages is a link
- **THEN** the prompt has the agent plan what replaces it and replace it before `init`
- **AND** if OpenSpec's skills were visible through it, tell the owner to run `openspec update` afterwards

#### Scenario: Hand copy that is not replaced
- **WHEN** a hand copy is of an item the toolkit does not ship or the owner does not select
- **THEN** the prompt has the agent leave it as it is

#### Scenario: Hand copies found
- **WHEN** the inventory finds hand copies of a skill that the toolkit ships
- **THEN** the prompt has the agent compare each with the toolkit's copy and replace it with
  `install --adopt <name>`

#### Scenario: Repository already on the toolkit
- **WHEN** the repository has `.agents/toolkit.json`
- **THEN** the prompt has the agent stop and say that `upgrade` is the way to a new release

### Requirement: Migration prompt is easy to find
The README's Adoption section and the opening of `docs/migrating.md` SHALL link to `docs/migration-prompt.md`.

#### Scenario: Owner wants an agent to migrate
- **WHEN** an owner whose repository has hand-written agent rules reads the Adoption section
- **THEN** it links them to a prompt they can paste into an agent session
