# Proposal

## Why

On Windows, a program started by name is looked for in the current folder before PATH. The toolkit
starts `git` by name, and `check`, `install` and `upgrade` run inside the consumer repository. A
branch that holds a `git.exe` at its root therefore has it run, with the user's permissions, by
anyone who runs `check` there, by hand or through the pre-push hook. Reproduced with a harmless
program. The security review of `add-ready-skill` found the same problem in that skill, where it is
fixed.

## What Changes

- The toolkit finds git in the absolute folders on PATH and starts it by its full path. The current
  folder, and empty or relative folders on PATH, are never searched, on any system.
- When a command hands over to a pinned release, it starts that release's code with the Windows
  option that takes the current folder out of the search. Releases up to v0.6.0 start `git` by name,
  and most consumers pin one of them.
- When git is not on PATH, the message and exit code 3 stay the same.

Out of scope: a toolkit copy of v0.6.0 or older that the user starts directly. It cannot be fixed
from here; the changelog says what to do.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `toolkit-source`: a new requirement: git is never taken from the current folder.

## Impact

- `agent_toolkit/source.py`; `tests/test_source.py`, `tests/test_handover.py`; `CHANGELOG.md`,
  `docs/roadmap.md`. No module is added and no relationship changes, so the C4 model stays as it is.
- Consumers: someone whose git is reachable only through a relative folder on PATH must make that
  folder absolute.
