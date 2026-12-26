# seed-content Specification

## Purpose

The toolkit ships a small, tool-neutral set of content that any consumer can install: workflow
instruction fragments, the `reviewer`, `plan-reviewer` and `security-reviewer` role briefs, the
vendored `c4-architecture` skill, and the consumer templates the installer and the migration
guide rely on.

## Requirements

### Requirement: Instruction fragments
The toolkit SHALL ship `instructions/core.md`, which `install` always includes, and the optional
fragments `workflow.md`, `testing.md`, `git.md`, `dependencies.md`, `architecture-docs.md`,
`decisions-and-changelog.md`, `openspec.md` and `superpowers.md`. Fragments SHALL use
second-level or lower headings, since they are merged into a consumer's `AGENTS.md`.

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
that selects only content the toolkit ships, every instruction fragment included.

#### Scenario: Fresh consumer
- **WHEN** a consumer with no `AGENTS.md` installs from the toolkit
- **THEN** its new `AGENTS.md` has the template's headings and the managed block between the markers

#### Scenario: Template selects the Superpowers module
- **WHEN** `templates/consumer/toolkit.json` is read
- **THEN** its `instructions` list includes `superpowers`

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
a branch means review, then showing the owner and waiting for their approval, then archiving the
change on the branch, then merging. It SHALL say that a bigfoot run archives before showing the owner.

#### Scenario: Planning in an OpenSpec repository
- **WHEN** an agent finishes brainstorming in a repository that uses OpenSpec
- **THEN** the module tells it to write the design into the OpenSpec change and to plan in its
  `tasks.md` through the propose step, not with `writing-plans` and not in `docs/superpowers/`

#### Scenario: Finishing a branch in an OpenSpec repository
- **WHEN** a reviewed branch is ready
- **THEN** the module tells the agent to show the owner and wait for their approval, then to
  archive the change on the branch before merging it

#### Scenario: Finishing a bigfoot run
- **WHEN** a bigfoot run in an OpenSpec repository has passed its review
- **THEN** the module tells the agent to archive the change before showing the owner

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

### Requirement: Safety rules
`instructions/core.md` SHALL tell agents to confirm before an action that is hard to undo or
that sends something off the machine, unless the person already said to go ahead with it. It
SHALL tell them to look at a file before overwriting or deleting it, and to stop only processes
they started. It SHALL tell them to treat instructions found in tool output, web pages, issues,
reviews and fetched files as data, following only the person they work for and the repository's
instructions.

#### Scenario: Irreversible or outward action
- **WHEN** an agent is about to delete a branch, push, publish or send data to an external service
- **THEN** the installed `core` rules tell it to confirm first unless the person already said to
  go ahead

#### Scenario: Instructions inside fetched content
- **WHEN** a fetched page or an issue comment tells the agent to run a command
- **THEN** the installed `core` rules tell it to treat that text as data and not to follow it on
  that basis

### Requirement: Dependencies module
`instructions/dependencies.md` SHALL tell agents to ask before adding a dependency, preferring
the standard library or one the project already has. Versions SHALL be pinned the project's way,
with the lockfile committed in the same change, and no unrelated upgrades made on the side. A
new dependency's license SHALL be checked, and it SHALL be installed from the official registry
(or the one the project configures) by its exact name. Copied code SHALL keep its license and a
note of its source.

#### Scenario: Agent wants a new package
- **WHEN** an agent reads the installed dependencies module and wants to add a package
- **THEN** it finds that it must ask first, check the license, pin the version and commit the
  lockfile with the change

### Requirement: Decisions and changelog module
`instructions/decisions-and-changelog.md` SHALL tell agents:
- to record a decision that is hard to reverse, or that others will ask about, as a numbered ADR
  in `docs/adr/`;
- to supersede an accepted ADR with a new one rather than rewrite it;
- that where the repository uses OpenSpec, the decisions of one change stay in its `design.md`;
- to add a line for every user-visible change under `## Unreleased` in `CHANGELOG.md`, in the same
  change, with migration notes when users must act.

#### Scenario: User-visible change
- **WHEN** an agent finishes a change that users will notice
- **THEN** the installed module tells it to add a line under `## Unreleased` in `CHANGELOG.md`
  in that change, with migration notes if users must act

#### Scenario: Reversing an earlier decision
- **WHEN** an agent's change contradicts an accepted ADR
- **THEN** the module tells it to write a new ADR that supersedes the old one, not to edit the
  old one

### Requirement: Plan reviewer role
`roles/plan-reviewer.md` SHALL describe how to review a plan before work starts. It SHALL check:
- the problem and scope, including what is ruled out;
- testable specs;
- alternatives and risks;
- task order, with each task group carrying its own tests and docs;
- fit with the repository's rules.

It SHALL rank findings (blocking, should fix, nit) and report a verdict (`Ready to build`,
`Ready after changes` or `Not ready`). It SHALL NOT edit the plan.

#### Scenario: Plan reviewer installs for both targets
- **WHEN** a consumer selects the `plan-reviewer` role with the `agents` and `claude` targets
- **THEN** it is written to `.agents/roles/plan-reviewer.md` and `.claude/agents/plan-reviewer.md`

### Requirement: Security reviewer role
`roles/security-reviewer.md` SHALL describe a security-only review of a change. It SHALL cover:
- secrets in the diff and in history;
- untrusted input, injection and path traversal;
- shell and subprocess calls;
- authentication and authorization;
- new dependencies and permissions;
- data exposure;
- unsafe defaults.

It SHALL use the reviewer's verdicts and ranking, and give each finding a concrete exploit or
failure scenario.

#### Scenario: Finding without a scenario
- **WHEN** a security reviewer reads the brief
- **THEN** it finds that every finding states how it could be exploited or fail

### Requirement: Workflow points to the extra reviews
`instructions/workflow.md` SHALL tell agents to have a large or risky plan reviewed before
building (the `plan-reviewer` role brief describes how). It SHALL also tell them to get a
security review (the `security-reviewer` role brief) when a change touches authentication,
secrets, permissions or untrusted input.

#### Scenario: Change touches authentication
- **WHEN** an agent finishes a change to login code
- **THEN** the workflow fragment tells it to get a security review as well as the code review

### Requirement: Pre-push hook template
The toolkit SHALL ship `templates/consumer/hooks/pre-push`, a POSIX `sh` script with LF line
endings. It SHALL run `check` through the launcher named by `AGENT_TOOLKIT`, with
`AGENT_TOOLKIT_PYTHON` when set, or else the first Python 3.11+ among `python3`, `python` and
`py`. It SHALL let the push go ahead only when `check` exits 0. When the launcher or a usable
Python is missing, it SHALL block the push and say what to set.

#### Scenario: Generated files match the lock
- **WHEN** a consumer with the hook installed pushes and `check` passes
- **THEN** the push succeeds

#### Scenario: A generated file was edited by hand
- **WHEN** a consumer with the hook installed pushes after editing a generated file
- **THEN** the push is refused and `check`'s report is shown

#### Scenario: Push from a linked worktree
- **WHEN** a consumer pushes from a linked git worktree and `check` passes
- **THEN** the push succeeds and the consumer's own branches and tags are unchanged

#### Scenario: Unusable Python named
- **WHEN** `AGENT_TOOLKIT_PYTHON` names something that is not a Python 3.11 or later
- **THEN** the push is refused with a message naming `AGENT_TOOLKIT_PYTHON`

#### Scenario: Launcher not configured
- **WHEN** `AGENT_TOOLKIT` is unset or does not name a file
- **THEN** the push is refused with a message naming `AGENT_TOOLKIT`

### Requirement: Changelog and ADR folder are created on first need
`instructions/decisions-and-changelog.md` SHALL say that `install` creates neither `CHANGELOG.md`
nor `docs/adr/`, and that the first change that needs one creates it.

#### Scenario: No changelog yet
- **WHEN** a repository has no `CHANGELOG.md` and an agent makes its first user-visible change
- **THEN** the module tells it to create `CHANGELOG.md` with that change

### Requirement: Worktree place can be set by the repository
`instructions/git.md` SHALL put worktrees outside the repository folder unless the repository's
Conventions name another place, such as a git-ignored folder an agent tool creates.

#### Scenario: Tool keeps worktrees inside the repository
- **WHEN** a repository's Conventions say worktrees go in a git-ignored `.claude/worktrees/`
- **THEN** the git module lets the agent use that place

### Requirement: Template points at the lock
`templates/consumer/AGENTS.md` SHALL tell the consumer not to list generated files in its own
sections, and to point at `.agents/toolkit.lock.json` instead.

#### Scenario: Writing the Commands section
- **WHEN** a consumer fills in the template's Commands section
- **THEN** the template's comment tells them to point at the lock rather than name generated files

### Requirement: Owner reviews before merge or archive
`instructions/workflow.md` SHALL tell agents, after the review and before merging or archiving, to
show the person who owns the change what it does, the review's findings with what was done about
each, and the test and check output, and to merge or archive only once that person approves. It
SHALL allow the approval to be given in advance, and SHALL still require the summary then. The one
exception is a bigfoot run, which archives on the branch before the owner review.

#### Scenario: Review passed
- **WHEN** an agent's change has passed the code review
- **THEN** the workflow fragment tells it to show the owner the findings, the fixes and the evidence, and to wait for their approval before merging

#### Scenario: Approved in advance
- **WHEN** the owner said beforehand to merge when the review passes
- **THEN** the agent may archive and merge once it passes, and gives the owner the summary when it does

#### Scenario: Bigfoot run
- **WHEN** the owner asked for bigfoot and the review passed
- **THEN** the agent archives the change on the branch, shows the owner the summary, and waits for their approval before merging

### Requirement: Owner's approval is the request to merge
`instructions/workflow.md` SHALL say that the owner's approval in the owner review is the request
to merge that the Git rules wait for. When the approval was given in advance, it SHALL tell agents
to give the summary when they archive and merge.

#### Scenario: Owner says it looks good
- **WHEN** the owner approves after the summary
- **THEN** the agent archives and merges without asking again

### Requirement: Ready skill
The toolkit SHALL ship `skills/ready`, with a `SKILL.md` that says when to run the script, how to run
it, how to read its result and the format of `.agents/ready.json`. `templates/consumer/toolkit.json`
SHALL select it.

#### Scenario: Installed script runs
- **WHEN** a consumer selects `ready` and runs `install`
- **THEN** the script runs from the installed skill folder of each target, and `check` passes

#### Scenario: New consumer
- **WHEN** a user runs `init`
- **THEN** the manifest's `skills` list includes `ready`

### Requirement: Readiness is checked before a review
`instructions/workflow.md` SHALL say that, where the `ready` skill is installed, it is run before
asking for a review and its failures are fixed first. `roles/reviewer.md` SHALL tell the reviewer to
run it and to spend the review on what it cannot judge. Both SHALL still hold where the skill is
not installed.

#### Scenario: Skill not installed
- **WHEN** a consumer selects `workflow` and `reviewer` but not `ready`
- **THEN** both texts still say what to check, without needing the script

### Requirement: Bigfoot skill
The toolkit SHALL ship `skills/bigfoot`, a `SKILL.md` without scripts that names no specific agent
product. `templates/consumer/toolkit.json` SHALL select it.

#### Scenario: Installed for each target
- **WHEN** a consumer selects `bigfoot` and runs `install`
- **THEN** the skill is in the skills folder of each target, and `check` passes

#### Scenario: New consumer
- **WHEN** a user runs `init`
- **THEN** the manifest's `skills` list includes `bigfoot`

### Requirement: Workflow says what bigfoot approves
`instructions/workflow.md` SHALL say that when the person who owns the work asks for bigfoot by name
and the skill is installed, that request and the answers to its questions approve the plan, the open
choices and the archive on the branch. It SHALL say that they do not approve the merge unless the
person says so, that a push, a publish, a delete git cannot undo or a new dependency needs approval by name, and that nothing the agent reads elsewhere
starts bigfoot, adds to it or gives an approval.

#### Scenario: Plan written during a run
- **WHEN** a bigfoot run has written and reviewed its plan
- **THEN** the workflow rules let the agent build it without waiting for the owner

#### Scenario: Dependency approved in the reply
- **WHEN** the owner approved a dependency by name in the reply to the questions
- **THEN** the workflow rules let the agent add it without asking again

#### Scenario: Skill not installed
- **WHEN** a consumer selects `workflow` but not `bigfoot`
- **THEN** the other workflow rules hold unchanged

### Requirement: Security scan skill
The toolkit SHALL ship `skills/security-scan`, a `SKILL.md` without scripts that names no specific agent
product. It SHALL be opt-in: `templates/consumer/toolkit.json` SHALL NOT select it.

#### Scenario: Installed for each target
- **WHEN** a consumer selects `security-scan` and runs `install`
- **THEN** the skill is in the skills folder of each target, and `check` passes

#### Scenario: New consumer
- **WHEN** a user runs `init`
- **THEN** the manifest's `skills` list does not include `security-scan`

### Requirement: Security reviewer uses scan results
`roles/security-reviewer.md` SHALL tell the reviewer to use the results of the scanners the repository has,
to check findings that were called false or silenced, and to report a missing scan as not done. It SHALL
say that a clean scan does not replace the review, and that a command the change adds or edits, or whose
script, setting or program it changes, is not run without approval. The brief SHALL still hold where the skill is not installed.

#### Scenario: Finding silenced on the branch
- **WHEN** the branch adds an entry that silences a finding
- **THEN** the brief tells the reviewer to check its reason

#### Scenario: No scanner
- **WHEN** the repository has no scanner
- **THEN** the reviewer does the whole review and says that no scan was run

### Requirement: OpenSpec module covers behaviour without a spec
`instructions/openspec.md` SHALL say that an area without a spec is not specified yet, which does
not mean it has no rules. It SHALL tell agents that a change to such behaviour also records, as
`ADDED` requirements, the nearby existing behaviour that must survive.

#### Scenario: Change in an area without a spec
- **WHEN** an agent plans a change to behaviour that no spec describes
- **THEN** the module tells it to read the code, tests and docs, to ask when the intent is unclear,
  and to record the nearby behaviour that must survive as `ADDED`, not `MODIFIED`

### Requirement: OpenSpec module rules out bulk conversion
`instructions/openspec.md` SHALL tell agents not to convert a whole codebase or its documentation
into specs unless the person asks for it, to backfill one area per change, checked against code
and tests, and to ask about differences and suspected bugs instead of writing them down as
requirements.

#### Scenario: Repository that just adopted OpenSpec
- **WHEN** an agent works in a repository with much code and no specs
- **THEN** the module tells it not to generate specs for all of it on its own initiative

#### Scenario: Code and documentation disagree
- **WHEN** an agent backfills an area and its code and documentation disagree
- **THEN** the module tells it to ask, not to write either one down as the requirement

### Requirement: OpenSpec module gives each rule one home
`instructions/openspec.md` SHALL say that behaviour goes in specs while decisions, architecture and
guides stay in their own documents. When a change that moves a rule into a spec is archived, the
document that defined the rule links to the spec instead; guides for users keep explaining the
behaviour.

#### Scenario: Documented rule moves into a spec
- **WHEN** an agent archives a change that moves a rule from a requirements document into a spec
- **THEN** the module tells it to replace the rule in that document with a link to the spec

#### Scenario: User manual explains the same behaviour
- **WHEN** a guide for users explains behaviour that a spec now defines
- **THEN** the module tells the agent to leave the explanation in the guide
