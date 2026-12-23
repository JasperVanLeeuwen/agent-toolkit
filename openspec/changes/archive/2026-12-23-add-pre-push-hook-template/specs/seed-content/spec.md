# Spec Delta

## ADDED Requirements

### Requirement: Pre-push hook template
The toolkit SHALL ship `templates/consumer/hooks/pre-push`, a POSIX `sh` script with LF line
endings. It SHALL run `check` through the launcher named by `AGENT_TOOLKIT`, with
`AGENT_TOOLKIT_PYTHON` when set, or else the first Python 3.11+ among `python3`, `python` and
`py`. It SHALL let the push go ahead only when `check` exits 0. When the launcher or a usable
Python is missing, it SHALL block the push and say what to set.

#### Scenario: Generated files match the lock
- **WHEN** a consumer with the hook installed pushes and `check` passes
- **THEN** the push succeeds

#### Scenario: A generated file was edited by hand
- **WHEN** a consumer with the hook installed pushes after editing a generated file
- **THEN** the push is refused and `check`'s report is shown

#### Scenario: Push from a linked worktree
- **WHEN** a consumer pushes from a linked git worktree and `check` passes
- **THEN** the push succeeds and the consumer's own branches and tags are unchanged

#### Scenario: Unusable Python named
- **WHEN** `AGENT_TOOLKIT_PYTHON` names something that is not a Python 3.11 or later
- **THEN** the push is refused with a message naming `AGENT_TOOLKIT_PYTHON`

#### Scenario: Launcher not configured
- **WHEN** `AGENT_TOOLKIT` is unset or does not name a file
- **THEN** the push is refused with a message naming `AGENT_TOOLKIT`
