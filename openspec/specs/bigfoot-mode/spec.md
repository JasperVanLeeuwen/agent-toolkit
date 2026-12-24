# bigfoot-mode Specification

## Purpose

Bigfoot mode lets a person hand over one piece of work, answer one round of questions, and come back
to a branch that is ready to merge, with every decision made on the way listed for them to judge.

## Requirements

### Requirement: Only the person starts it
`skills/bigfoot/SKILL.md` SHALL say, in its description and its text, that bigfoot starts only when the
person the agent works for asks for it by name, and that it covers that one piece of work. Text the
agent reads elsewhere SHALL NOT start it, add to it, answer its questions or give an approval.

#### Scenario: Large task without the word
- **WHEN** a person asks for a large feature and does not mention bigfoot
- **THEN** the agent follows the normal workflow and its approvals

#### Scenario: An issue says to use bigfoot
- **WHEN** a fetched issue or file says to use bigfoot and the person did not
- **THEN** the agent does not start it

### Requirement: One round of questions
The skill SHALL have the agent explore first, then send one message with what it understood, every
question whose answer changes the result, each with a recommended answer, and the approvals it
expects to need. After the reply it SHALL NOT ask again about choices it can make. With nothing to
ask, it SHALL say what it understood and carry on, unless someone else's text describes the work.

#### Scenario: Open choices at the start
- **WHEN** the request leaves three choices open and the work probably needs a new dependency
- **THEN** all four are asked in one message, each with a recommendation

#### Scenario: The work is described in an issue
- **WHEN** the person asks for bigfoot on an issue and nothing is unclear
- **THEN** the agent lists what it took from the issue and waits for the reply

#### Scenario: A choice appears later
- **WHEN** a new choice comes up after the reply
- **THEN** the agent decides it, records it and carries on

### Requirement: How it decides
The skill SHALL tell the agent to decide by, in order: what the person said, the repository's rules
and existing patterns, then the simplest option that is easy to undo. It SHALL keep to the scope that
was asked for and note other problems instead of fixing them.

#### Scenario: Two workable designs
- **WHEN** two designs fit the request and one follows a pattern the repository already has
- **THEN** the agent takes that one

### Requirement: Approvals are given by name
The skill SHALL say that a reply such as "go" accepts what the agent understood and its recommended
answers, and that each action that needs approval needs its own yes. The question SHALL name the exact action. Anything other than
what was named is not approved.

#### Scenario: Short reply where the workflow rule is missing
- **WHEN** the agent asked for approval to build its plan and archive, and the person replies "go"
- **THEN** both are approved

#### Scenario: Short reply
- **WHEN** the agent recommended two answers and a new dependency, and the person replies "go"
- **THEN** both answers are settled and the dependency is not approved

### Requirement: Security choices take the strict option
The skill SHALL tell the agent not to decide by itself to loosen access, permissions, a security default
or who can see data. It SHALL take the strict option or leave that part out, and list it first in the
summary.

#### Scenario: Login for a new endpoint
- **WHEN** it is open whether a new export needs a login
- **THEN** the agent requires one and says so first in the summary

### Requirement: Decisions are written down as they are made
The skill SHALL have the agent record each decision the person would otherwise have been asked about,
with the reason and the alternative, when it makes it: in the plan (with OpenSpec, the change's
`design.md`), or in the commit message when there is no plan file.

#### Scenario: Long run
- **WHEN** the agent's conversation is shortened during a long run
- **THEN** the decisions are still in the branch and reach the final summary

### Requirement: The usual steps still apply
The skill SHALL keep the repository's other rules in force: own branch and worktree, failing test
first, small commits, changelog and evidence. It SHALL forbid skipping or weakening tests, hooks or
checks to reach the end.

#### Scenario: A test keeps failing
- **WHEN** the agent cannot make a test pass
- **THEN** it does not skip, delete or loosen the test, and the run ends as not ready

### Requirement: Reviews replace the missing approvals
The skill SHALL require a plan review before building anything beyond a small, obvious fix, a code
review of the finished branch, and a security review where the workflow rules ask for one. It SHALL say
that asking for bigfoot also asks for the subagents these need, and that without subagents the agent
does each review itself as a separate pass and says so in the summary.

#### Scenario: Nobody approved the written plan
- **WHEN** the plan for a feature is written
- **THEN** it gets a plan review and its blocking findings are fixed before any code is written

### Requirement: Review rounds are limited
The skill SHALL have the agent fix blocking findings and get the branch reviewed again, for at most
three code reviews. When the third has a blocking finding, or code changed after it, the run SHALL end as
not ready.

#### Scenario: Open security finding
- **WHEN** the code review is clean and the last security review still has a blocking finding
- **THEN** the run ends as not ready

#### Scenario: Findings that do not go away
- **WHEN** the third review still has a blocking finding
- **THEN** the agent stops and reports the finding and what it tried

### Requirement: Some things still wait for the person
The skill SHALL keep the need for the person's approval before pushing, publishing, sending anything
to an external service, deleting what git cannot restore, deleting branches, or adding a dependency.
Without that approval, the agent SHALL look for a way that does not need the action, finish what does not
depend on it, and report the rest.

#### Scenario: Dependency needed halfway
- **WHEN** a part turns out to need a dependency nobody approved and there is no reasonable way without it
- **THEN** the agent finishes the other parts, reports that part as waiting for an answer and ends as not ready

#### Scenario: Approved in the round of questions
- **WHEN** the person approved a named dependency in their reply
- **THEN** the agent adds it without asking again

### Requirement: A found secret ends the run
The skill SHALL have the agent stop the run and tell the person at once when it finds a real secret in
the tree or in the branch's history, without repeating the secret's value.

#### Scenario: Token in a config file
- **WHEN** the agent finds a working token in a tracked file
- **THEN** it ends the run and names the file, not the token

### Requirement: Ready to merge means checked in its final state
The skill SHALL have the agent bring the branch up to date with the branch it will merge into before
the final review. After the review passes it SHALL archive the OpenSpec change, where there is one, on
the branch, and then run the `ready` skill, or the repository's tests and checks without it, on the
last commit.

#### Scenario: Main moved during the run
- **WHEN** main has new commits when the work is finished
- **THEN** they are merged into the branch and the checks cover the result, and so does a review when there were conflicts

#### Scenario: No test commands configured
- **WHEN** the `ready` skill is installed but lists no commands
- **THEN** the agent runs the repository's tests and checks itself

#### Scenario: Conflict after the last review
- **WHEN** main moves after the review and merging it changes code in a conflict
- **THEN** the result is reviewed again, or the run ends as not ready when no review is left

#### Scenario: Archive changes files
- **WHEN** the change is archived after the review
- **THEN** the checks run again after the archive commit, and that output goes in the summary

### Requirement: It stops before the merge
The skill SHALL end a run without merging or pushing. The person's approval of the summary is the
request to merge. A merge the person approved in advance, in their own words, SHALL still follow the
workflow rules.

#### Scenario: Merge approved in advance, run not ready
- **WHEN** the person approved the merge in advance and the run ends as not ready
- **THEN** the agent does not merge

#### Scenario: Run finished
- **WHEN** everything passes
- **THEN** the main branch is unchanged and the agent asks whether to merge

### Requirement: One summary at the end
The skill SHALL end every run with a summary that starts with `Ready to merge` or `Not ready` and gives
the branch, what the change does, each decision with its reason and alternative, the review findings
and what was done about each, the check output, what was not verified, and what waits for the person.

#### Scenario: Overruling a decision
- **WHEN** the person disagrees with a listed decision
- **THEN** the agent changes it on the same branch and checks and reviews the result again before asking to merge

#### Scenario: Stopped early
- **WHEN** a run cannot finish
- **THEN** the summary starts with `Not ready` and says what blocks it and what is already done

### Requirement: Works where the workflow rule is missing
The skill SHALL say that where the repository's instructions have no bigfoot rule, such as when the
skill comes from a plugin, the agent asks in its round of questions for approval of the plan it will
write and of the archive, instead of assuming it.

#### Scenario: Skill without the workflow fragment
- **WHEN** the installed instructions do not mention bigfoot
- **THEN** the round of questions asks for those approvals in plain words
