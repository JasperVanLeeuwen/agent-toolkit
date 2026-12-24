# Spec Delta

## MODIFIED Requirements

### Requirement: Usage errors
The CLI SHALL treat a missing command, an unknown command or an unknown option as a usage
error: it prints the problem and a pointer to `--help` on stderr and exits with code 2. A usage
error that already explains every way forward, such as the choice between
`--migrate-claude-md` and `--keep-claude-md`, SHALL be printed without the pointer.

#### Scenario: Unknown command
- **WHEN** the user runs `agent-toolkit frobnicate`
- **THEN** stderr contains `unknown command "frobnicate"` and the exit code is 2

#### Scenario: No command
- **WHEN** the user runs `agent-toolkit` with no arguments
- **THEN** usage is printed to stderr and the exit code is 2

#### Scenario: Error that explains the choice
- **WHEN** `install` stops because `CLAUDE.md` has content and no flag says what to do with it
- **THEN** stderr explains both flags, does not contain "Run `agent-toolkit --help` for usage.", and the exit code is 2
