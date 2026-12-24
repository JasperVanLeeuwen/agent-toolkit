## Why

The README's Workflow section lists the steps and the owner's part as tables, but nobody can read
one piece of work from request to merge in one place, with who does each step. People in a
consumer repository asked how they would use the toolkit once it is installed.

## What Changes

- `docs/using-the-toolkit.md`: what `install` put in the repository; one piece of work, start to
  finish, saying for each step whether you or the agent acts and which fragment or role brief is
  behind it; keeping the setup honest; taking a new release.
- The README's Workflow section links to it; `AGENTS.md`'s layout names it.
- Changelog line and roadmap row.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolkit-docs`: a consumer walkthrough.

## Impact

- Docs only: `docs/using-the-toolkit.md`, `README.md`, `AGENTS.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- New test file `tests/test_walkthrough.py`.
