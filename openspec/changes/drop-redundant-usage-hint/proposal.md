# Proposal

## Why

When `install` stops because `CLAUDE.md` already has content, the error lists both flags and
says nothing was changed. The CLI then adds "Run `agent-toolkit --help` for usage.", which tells
the reader nothing the error has not already said. Listed as a known gap in `docs/roadmap.md`.

## What Changes

- A usage error can say it needs no pointer to `--help`. The CLI prints the pointer only for
  errors that need it, as before for every other usage error.
- The `CLAUDE.md` error is the one that says so: it already explains the choice.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `cli`: a usage error that already explains what to do is printed without the `--help` pointer.

## Impact

- `agent_toolkit/errors.py`, `agent_toolkit/cli.py`, `agent_toolkit/plan.py`; tests in
  `tests/test_cli.py` and `tests/test_install.py`; `CHANGELOG.md`; `docs/roadmap.md`.
- Consumers: one line less on stderr from that error. Nothing to do.
