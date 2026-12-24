# 0004. Skill scripts may run the commands a repository lists

## Status

Accepted, 2026-12-24. Amends [ADR 0002](0002-python-standard-library-only.md) for scripts shipped in
skills.

## Context

ADR 0002 says git is the only outside program the toolkit's code calls. The `ready` skill ships a
script that establishes whether a change is ready for review. The most important fact it has to
establish is that the repository's own tests and linters pass, and only running them shows that.

## Decision

A script shipped in a skill may run git and the commands that the consumer repository lists in a file
it owns (`.agents/ready.json` for `ready`):

- each command is an argument list, started without a shell;
- the script never guesses a command and never takes one from its arguments;
- the script stays standard library only, as ADR 0002 says.

The toolkit's own commands (`agent_toolkit/`) still run only git.

## Alternatives considered

- **Running only git.** The script would check branches and files and leave the tests to the agent.
  That leaves out the check that matters most, and the one whose output costs the most to read.
- **New toolkit commands** instead of a script in a skill. There would be one copy of the code, but
  the agent would have to know where the toolkit is on each machine, and the CLI itself would start
  running other programs.
- **Git hooks only.** They cannot be forgotten, but they run after the agent has done its work, and
  they need setting up in every clone.

## Consequences

- Running the script runs code the repository chose, with the user's permissions. That is the same
  trust as running its tests.
- A change to `.agents/ready.json` changes what runs, so it is reviewed like code.
- The file belongs to the consumer: `install` never writes it and `check` ignores it.
