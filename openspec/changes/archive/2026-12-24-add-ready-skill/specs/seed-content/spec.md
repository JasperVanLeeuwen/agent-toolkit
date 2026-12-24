# Spec Delta

## ADDED Requirements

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
