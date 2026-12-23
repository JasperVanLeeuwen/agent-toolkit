# Proposal

## Why

Every later piece of the toolkit (validate, install, check, generate) needs a command-line
entry point and a way to read `SKILL.md` frontmatter. ADR 0002 (standard library only) rules
out PyYAML and CLI frameworks, so both must be built from the standard library first, and
built strictly enough that later commands can trust them.

## What Changes

- Add the launcher `agent-toolkit.py`: checks the Python version using syntax any Python can
  parse, then runs `agent_toolkit.cli`. Supports `--help` and `--version`; unknown commands
  are usage errors.
- Define the exit-code contract every command follows: 0 ok, 1 check/validation failed,
  2 usage error, 3 environment error.
- Add a frontmatter parser for the YAML subset skills use (plain, quoted and block scalars,
  nested maps, simple lists, comments), which rejects everything else with the line number.

## Capabilities

### New Capabilities
- `cli`: the `agent-toolkit` command: dispatch, help, version, runtime check, exit codes.
- `skill-frontmatter`: reading the YAML frontmatter of `SKILL.md` and role files: the
  accepted subset, its value types, and how unsupported input is rejected.

### Modified Capabilities

## Impact

- New files: `agent-toolkit.py`, `agent_toolkit/{__init__,__main__,cli,errors,frontmatter}.py`,
  `tests/{__init__,helpers,test_cli,test_frontmatter}.py`.
- No dependencies are added; `python -m unittest` becomes meaningful from this change on.
