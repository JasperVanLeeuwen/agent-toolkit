# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
