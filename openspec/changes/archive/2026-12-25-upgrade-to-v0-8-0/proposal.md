# Proposal

## Why

`v0.8.0` is tagged and pushed. The release steps in `AGENTS.md` say the next change upgrades this
repository's own toolkit to it. The release also offers the `security-scan` skill, and the owner said yes
to it for this repository.

## What Changes

- `python agent-toolkit.py upgrade v0.8.0 --add security-scan`: the manifest pins `v0.8.0` and selects the
  skill, the lock records the commit and hashes, and the generated files carry the new version. Two files
  are new, one for each target. The `security-reviewer` brief gains its rules about scan results.
- `AGENTS.md` names the skill among the installed copies.
- A section `## Unreleased` with a line in `CHANGELOG.md`.

The scanners themselves are not installed or added to `.agents/ready.json`; the skill leaves that to a person.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
(none)

## Impact

- `.agents/`, `.claude/`, `AGENTS.md`, `CHANGELOG.md`.
- Consumers: none.
- Everyone who works here with an older toolkit copy for the hook should replace it to be asked about new
  items; `check` works with either.
