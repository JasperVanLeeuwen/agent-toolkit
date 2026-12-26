# Proposal

## Why

The `security-scan` skill's command for "Secrets, all history" scans every branch, tag and stash. The help text of
Betterleaks 2.0.3 says that leaving out `--revision` means "scan HEAD". On 2026-12-26 an agent believed the help, told the
owner that other branches had not been scanned, and suggested a "fix" that would have made the skill wrong.

Checked the same day in a scratch repository with a made-up token on another branch, on a commit only a tag reaches, and
in a stash: the command found all three. The documentation at the tag `v2.0.3` (`docs/scanning.md`) says the default
is "the history reachable from HEAD and every ref except `refs/notes/*`".

## What Changes

- The skill says, below its table of commands, what the scan of all history covers, and that `--help` says otherwise.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `security-scan`: the skill says which refs the scan of all history covers.

## Impact

- `skills/security-scan/SKILL.md`, `tests/test_security_scan.py`, `CHANGELOG.md`.
- Consumers: one sentence more in the skill. The commands stay the same.
