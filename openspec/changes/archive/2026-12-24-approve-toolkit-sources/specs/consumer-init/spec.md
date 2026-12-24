# Spec Delta

## ADDED Requirements

### Requirement: init says when a source needs approval
When `--source` names a source other than the template's, `init` SHALL say that `install` runs its code
only once it is approved, and how to approve it, whether or not it is approved already. For a source
that can never be approved it SHALL say that instead. It SHALL still need neither git nor the network.

#### Scenario: Fork
- **WHEN** a user runs `init --source https://example.org/fork.git`
- **THEN** the manifest is written, the exit code is 0, and the output holds the approval command

#### Scenario: Folder inside the repository
- **WHEN** a user runs `init --source ./tools/toolkit`
- **THEN** the output says that such a source is refused and holds no approval command

#### Scenario: Default source
- **WHEN** a user runs `init` without `--source`
- **THEN** the output does not mention approval
