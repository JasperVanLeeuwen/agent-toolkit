# Proposal

## Why

The `security-scan` skill lists what its scan of all history leaves out, so that an agent reports it. The list misses
four places. Tried on 2026-12-26 with Betterleaks 2.0.3 in a scratch repository, with a made-up token in each:

| Place | The skill's command | With `reflogs,notes,tag-messages` added to `--include` |
| --- | --- | --- |
| Another branch, a remote-tracking branch, a commit only a tag reaches | found | found |
| Newest stash | found | found |
| Older stash | missed | found |
| Commit dropped by a reset, which only the reflog remembers | missed | found |
| Git note | missed | found |
| Message of an annotated tag | missed | found |

The command gives no warning, so an agent could call these places clean.

An earlier version of this change said instead that the command covers every stash and that `--help` contradicts it.
The review showed that both were wrong.

## What Changes

- The list in the skill names the four places, and the option that adds them.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `security-scan`: the limits it reports include older stashes.

## Impact

- `skills/security-scan/SKILL.md`, `tests/test_security_scan.py`, `CHANGELOG.md`.
- Consumers: one line more in the skill. The commands stay the same.
