# Spec Delta

## ADDED Requirements

### Requirement: init says when a source needs approval
When `--source` names a source other than the template's or the started copy's own folder, `init`
SHALL say that `install` runs its code only once it is approved, and how to approve it. It SHALL
still need neither git nor the network.

#### Scenario: Fork
- **WHEN** a user runs `init --source https://example.org/fork.git`
- **THEN** the manifest is written, the exit code is 0, and the output holds the approval command

#### Scenario: Default source
- **WHEN** a user runs `init` without `--source`
- **THEN** the output does not mention approval
