# seed-content Specification

## Purpose

The toolkit ships a small, tool-neutral set of content in v0.1.0 that any consumer can install:
workflow instruction fragments, a reviewer role brief, the vendored `c4-architecture` skill, and
the consumer templates the installer and the migration guide rely on.

## Requirements

### Requirement: Instruction fragments
The toolkit SHALL ship `instructions/core.md`, which `install` always includes, and the optional
fragments `workflow.md`, `testing.md`, `git.md`, `architecture-docs.md` and `openspec.md`.
Fragments SHALL use second-level or lower headings, since they are merged into a consumer's
`AGENTS.md`.

#### Scenario: Fragments install into a consumer
- **WHEN** a consumer selects every fragment and runs `install`
- **THEN** the managed block in its `AGENTS.md` holds `core` first and then each selected fragment

### Requirement: Workflow rules
Together the fragments SHALL state: plan before building (with OpenSpec where the repo uses it: explore, propose,
apply, archive, with `tasks.md` as the plan); write a failing test first; find a bug's root cause
before fixing it; show test output before claiming work is done; get a code review before merging
or archiving; work in git worktrees; and keep the C4 model in `docs/architecture/` in step with
the code.

#### Scenario: Every rule is present
- **WHEN** the shipped fragments are read together
- **THEN** each of those rules is stated in one of them

### Requirement: Content is tool-neutral
Instruction fragments and role briefs SHALL NOT name a specific agent product or plugin (such as
Claude, Codex, Cursor, Copilot, Gemini or Superpowers) and SHALL NOT hold facts about one consumer
repository. Tool-specific ways of following the rules, Superpowers included, belong in
`adapters/<tool>/README.md`.

#### Scenario: Product names
- **WHEN** the shipped fragments and role briefs are searched for agent product names
- **THEN** none is found

### Requirement: OpenSpec module
`instructions/openspec.md` SHALL tell agents that the OpenSpec skills and marker files belong to
OpenSpec, that they are refreshed with `openspec update`, and that they are never edited by hand,
copied or moved.

#### Scenario: Agent asked to change an OpenSpec skill
- **WHEN** an agent reads the installed OpenSpec module
- **THEN** it finds that the way to change those skills is `openspec update`, not an edit

### Requirement: Reviewer role
`roles/reviewer.md` SHALL describe what a reviewer checks (correctness against the plan and specs,
tests and their evidence, the repository's hard rules, security, and the changelog), how findings
are ranked (blocking, should fix, nit), and the shape of the report (a verdict, then findings with
file and line, each with the problem and a suggested fix).

#### Scenario: Role installs for both targets
- **WHEN** a consumer selects the `reviewer` role with the `agents` and `claude` targets
- **THEN** it is written to `.agents/roles/reviewer.md` and `.claude/agents/reviewer.md`

### Requirement: Vendored C4 skill
The toolkit SHALL ship `skills/c4-architecture` vendored from
`https://github.com/softaworks/agent-toolkit`, subpath `skills/c4-architecture`, at commit
`3027f20f3181758385a1bb8c022d4041dfb4de84`, under the MIT license, with the upstream license file
in the skill folder and no local changes.

#### Scenario: Provenance
- **WHEN** `vendor/vendor.json` is read
- **THEN** it lists `c4-architecture` with that source, subpath, commit, `MIT` and an empty `localChanges`

### Requirement: Consumer templates
The toolkit SHALL ship `templates/consumer/AGENTS.md`, from which `install` creates a missing
`AGENTS.md`, with one managed-block marker pair and headings for the facts the consumer owns
(commands, architecture, conventions); and `templates/consumer/toolkit.json`, a starting manifest
that selects only content the toolkit ships.

#### Scenario: Fresh consumer
- **WHEN** a consumer with no `AGENTS.md` installs from the toolkit
- **THEN** its new `AGENTS.md` has the template's headings and the managed block between the markers

### Requirement: Consumer CI template
The toolkit SHALL ship `templates/consumer/ci/agent-toolkit.yml`, a GitHub Actions workflow for
consumer repos. On each push and pull request it reads the source and ref from
`.agents/toolkit.json`, fetches that ref with git, and runs that toolkit's `check`. It SHALL
install no packages. It SHALL work for a tag, a branch or a full commit SHA as the ref.

#### Scenario: Drift fails the consumer's CI
- **WHEN** a consumer has copied the template to `.github/workflows/` and a pull request edits a
  generated skill file
- **THEN** the workflow's `check` step fails with exit code 1

#### Scenario: No package install
- **WHEN** the template is read
- **THEN** no step runs `pip`, `pipx`, `uv` or another package installer
