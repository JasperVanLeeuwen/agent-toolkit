## MODIFIED Requirements

### Requirement: Instruction fragments
The toolkit SHALL ship `instructions/core.md`, which `install` always includes, and the optional
fragments `workflow.md`, `testing.md`, `git.md`, `architecture-docs.md`, `openspec.md` and
`superpowers.md`. Fragments SHALL use second-level or lower headings, since they are merged into a
consumer's `AGENTS.md`.

#### Scenario: Fragments install into a consumer
- **WHEN** a consumer selects every fragment and runs `install`
- **THEN** the managed block in its `AGENTS.md` holds `core` first and then each selected fragment

### Requirement: Content is tool-neutral
Instruction fragments and role briefs SHALL NOT name a specific agent product (such as Claude,
Codex, Cursor, Copilot, Gemini, Windsurf or Aider) and SHALL NOT hold facts about one consumer
repository. Only `instructions/superpowers.md` MAY name Superpowers and its skills; no other
fragment or role brief SHALL. Tool-specific ways of following the rules, such as how to install
Superpowers, belong in `adapters/<tool>/README.md`.

#### Scenario: Product names
- **WHEN** the shipped fragments and role briefs are searched for agent product names
- **THEN** none is found

#### Scenario: Superpowers named only in its fragment
- **WHEN** the shipped fragments and role briefs are searched for "Superpowers"
- **THEN** it is found only in `instructions/superpowers.md`

### Requirement: Consumer templates
The toolkit SHALL ship `templates/consumer/AGENTS.md`, from which `install` creates a missing
`AGENTS.md`, with one managed-block marker pair and headings for the facts the consumer owns
(commands, architecture, conventions); and `templates/consumer/toolkit.json`, a starting manifest
that selects only content the toolkit ships, every instruction fragment included.

#### Scenario: Fresh consumer
- **WHEN** a consumer with no `AGENTS.md` installs from the toolkit
- **THEN** its new `AGENTS.md` has the template's headings and the managed block between the markers

#### Scenario: Template selects the Superpowers module
- **WHEN** `templates/consumer/toolkit.json` is read
- **THEN** its `instructions` list includes `superpowers`

## ADDED Requirements

### Requirement: Superpowers module
`instructions/superpowers.md` SHALL tell agents to use the Superpowers skill for each workflow
step (designing, planning, carrying out a plan, failing test first, debugging, evidence before
claims, review, worktrees, finishing a branch), naming each skill, and SHALL say that where the
repository's rules and a skill's defaults differ, the repository's rules win.

#### Scenario: Each step names its skill
- **WHEN** an agent reads the installed Superpowers module
- **THEN** it finds `brainstorming`, `writing-plans`, `executing-plans`,
  `subagent-driven-development`, `test-driven-development`, `systematic-debugging`,
  `verification-before-completion`, `requesting-code-review`, `receiving-code-review`,
  `using-git-worktrees` and `finishing-a-development-branch`

#### Scenario: Conflicting default
- **WHEN** a skill's default differs from a rule elsewhere in the repository's `AGENTS.md`
- **THEN** the module tells the agent to follow `AGENTS.md`

### Requirement: Superpowers fits OpenSpec
`instructions/superpowers.md` SHALL say that where the repository uses OpenSpec, OpenSpec's
propose step takes the place of `writing-plans`: the design goes into the OpenSpec change and the
plan is its `tasks.md`, with no design or plan file under `docs/superpowers/`; and that finishing
a branch means review, then archiving the change on the branch, then merging.

#### Scenario: Planning in an OpenSpec repository
- **WHEN** an agent finishes brainstorming in a repository that uses OpenSpec
- **THEN** the module tells it to write the design into the OpenSpec change and to plan in its
  `tasks.md` through the propose step, not with `writing-plans` and not in `docs/superpowers/`

#### Scenario: Finishing a branch in an OpenSpec repository
- **WHEN** a reviewed branch is ready
- **THEN** the module tells the agent to archive the change on the branch before merging it

### Requirement: Superpowers worktrees follow the Git rules
`instructions/superpowers.md` SHALL tell agents to put worktrees where the Git rules say, even when
their tool has its own worktree command, using `git worktree add` when that command cannot put
the worktree there, and to clean up only worktrees in that place.

#### Scenario: Tool with its own worktree command
- **WHEN** an agent's tool creates worktrees inside the repository by default
- **THEN** the module tells it to create the worktree where the Git rules say instead

### Requirement: Superpowers is never required
`instructions/superpowers.md` SHALL say that when the Superpowers skills are not available, agents
follow the repository's rules as written, and do not stop or ask the person to install anything.

#### Scenario: Skills not installed
- **WHEN** an agent reads the module and has no Superpowers skills
- **THEN** it carries on under the rules in `AGENTS.md` without asking for an install
