# Spec Delta

## ADDED Requirements

### Requirement: The reach of the history scan is stated
The skill SHALL say that the suggested secrets scan of all history covers every branch, tag and stash, and SHALL say so
where the scanner's own help text differs.

#### Scenario: Token on another branch
- **WHEN** an agent runs the documented scan of all history on `main` and reports what was scanned
- **THEN** the skill tells it that the other branches, the tags and the stashes were scanned too
