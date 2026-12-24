# Spec Delta

## ADDED Requirements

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
