# Spec Delta

## ADDED Requirements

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
