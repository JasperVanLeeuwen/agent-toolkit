# Spec Delta

## ADDED Requirements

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
