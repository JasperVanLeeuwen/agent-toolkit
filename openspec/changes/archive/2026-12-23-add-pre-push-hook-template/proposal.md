# Proposal

## Why

The README and the migration guide tell consumers to run `check` before every merge, "by hand or
in a git hook", but the toolkit ships no hook. A step done by hand gets skipped. Since the
consumer CI template was removed, a hook is the only thing that makes the rule hold.

## What Changes

- New `templates/consumer/hooks/pre-push`: a POSIX `sh` script that runs `agent-toolkit check`
  before every push and blocks the push when it fails.
  - It finds the launcher through the `AGENT_TOOLKIT` environment variable: the path to
    `agent-toolkit.py`, in any toolkit copy, since `check` hands over to the pinned version.
  - It uses the first Python 3.11+ it finds: `AGENT_TOOLKIT_PYTHON`, then `python3`, `python`,
    `py`.
  - When either is missing, it blocks the push with a message that says what to set.
- The README (step 5) and `docs/migrating.md` ("Check and commit") show how to install it: copy it
  to `.githooks/pre-push`, then run `git config core.hooksPath .githooks`.
- Not in this change: `install` writing the hook automatically. Hooks run code on every
  developer's machine, so each repository opts in by committing it.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `seed-content`: a new requirement for the pre-push hook template.

## Impact

- New `templates/consumer/hooks/pre-push`, committed as executable.
- Tests: a new `tests/test_hook_template.py` pushes to a local bare repository through the hook
  (git runs it, so no other program is called directly).
- Docs: `README.md`, `docs/migrating.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers: opt-in.
