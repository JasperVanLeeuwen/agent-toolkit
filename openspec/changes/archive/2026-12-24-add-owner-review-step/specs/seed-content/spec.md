# Spec Delta

## ADDED Requirements

### Requirement: Owner reviews before merge or archive
`instructions/workflow.md` SHALL tell agents, after the review and before merging or archiving, to
show the person who owns the change what it does, the review's findings with what was done about
each, and the test and check output, and to merge or archive only once that person approves. It
SHALL allow the approval to be given in advance, and SHALL still require the summary then.

#### Scenario: Review passed
- **WHEN** an agent's change has passed the code review
- **THEN** the workflow fragment tells it to show the owner the findings, the fixes and the evidence, and to wait for their approval before merging

#### Scenario: Approved in advance
- **WHEN** the owner said beforehand to merge when the review passes
- **THEN** the agent may archive and merge once it passes, and gives the owner the summary when it does

### Requirement: Owner's approval is the request to merge
`instructions/workflow.md` SHALL say that the owner's approval in the owner review is the request
to merge that the Git rules wait for. When the approval was given in advance, it SHALL tell agents
to give the summary when they archive and merge.

#### Scenario: Owner says it looks good
- **WHEN** the owner approves after the summary
- **THEN** the agent archives and merges without asking again

## MODIFIED Requirements

### Requirement: Superpowers fits OpenSpec
`instructions/superpowers.md` SHALL say that where the repository uses OpenSpec, OpenSpec's
propose step takes the place of `writing-plans`: the design goes into the OpenSpec change and the
plan is its `tasks.md`, with no design or plan file under `docs/superpowers/`; and that finishing
a branch means review, then showing the owner and waiting for their approval, then archiving the
change on the branch, then merging.

#### Scenario: Planning in an OpenSpec repository
- **WHEN** an agent finishes brainstorming in a repository that uses OpenSpec
- **THEN** the module tells it to write the design into the OpenSpec change and to plan in its
  `tasks.md` through the propose step, not with `writing-plans` and not in `docs/superpowers/`

#### Scenario: Finishing a branch in an OpenSpec repository
- **WHEN** a reviewed branch is ready
- **THEN** the module tells the agent to show the owner and wait for their approval, then to
  archive the change on the branch before merging it
