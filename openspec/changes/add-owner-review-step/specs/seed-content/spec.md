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
- **THEN** the agent may merge once it passes, and still gives the owner the summary

### Requirement: Superpowers finishing includes the owner review
`instructions/superpowers.md` SHALL list showing the owner among the steps of finishing a branch,
after fixing the review's blocking findings and before archiving and merging.

#### Scenario: Finishing a branch with Superpowers
- **WHEN** an agent finishes a branch with `finishing-a-development-branch`
- **THEN** the Superpowers fragment has it show the owner before it archives and merges
