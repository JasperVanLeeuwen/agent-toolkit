# Spec Delta

## ADDED Requirements

### Requirement: The skill declares its scanners
The skill SHALL say in its `compatibility` field which scanner it recommends for secrets and which for dependencies,
with a link to each and when each is useful, and that a person installs them. They SHALL be the scanners its body
suggests.

#### Scenario: Offered to a repository without dependency files
- **WHEN** `security-scan` is offered to a repository without a package manager
- **THEN** the offer says that Betterleaks is useful in any repository, and that OSV-Scanner is for repositories with
  dependency files

#### Scenario: Another scanner in the body
- **WHEN** the body suggests another scanner than the field names
- **THEN** the toolkit's tests fail
