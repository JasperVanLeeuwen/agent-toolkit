# cli Specification

## Purpose

The `agent-toolkit` command is the single entry point people, CI jobs and git hooks use to
install, check and validate toolkit content; this capability fixes how it starts and exits.

## Requirements

### Requirement: Runtime check before anything else
The launcher SHALL verify that it runs on Python 3.11 or later before importing any toolkit
module, and SHALL otherwise print one line naming the required and the actual version and
exit with code 3.

#### Scenario: Python too old
- **WHEN** the launcher is started with Python 3.10
- **THEN** it prints `agent-toolkit needs Python 3.11 or later; this is 3.10.<patch>` to stderr
- **AND** it exits with code 3 without running any command

#### Scenario: Supported Python
- **WHEN** the launcher is started on Python 3.11 or later
- **THEN** it continues to command dispatch

### Requirement: Help and version
The CLI SHALL print usage listing every available command for `--help` or `help` and exit 0,
and SHALL print the version from `pyproject.toml` for `--version` and exit 0.

#### Scenario: Help
- **WHEN** the user runs `agent-toolkit --help`
- **THEN** stdout lists each command with a one-line description and the exit code is 0

#### Scenario: Version
- **WHEN** the user runs `agent-toolkit --version`
- **THEN** stdout is the `project.version` of the toolkit's `pyproject.toml` and the exit code is 0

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

### Requirement: Exit-code contract
Every command SHALL exit 0 on success, 1 when a check or validation finds problems, 2 on a
usage error and 3 on an environment error such as a missing git or a failed fetch.

#### Scenario: Known error
- **WHEN** a command fails with a toolkit error
- **THEN** the CLI prints only its message, without a traceback, and exits with its code

#### Scenario: Unexpected internal error
- **WHEN** a command raises an exception that is not a toolkit error
- **THEN** the CLI prints the message and traceback to stderr and exits with code 3
