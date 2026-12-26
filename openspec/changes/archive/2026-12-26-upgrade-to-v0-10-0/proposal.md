# Proposal

## Why

`v0.10.0` is tagged and pushed. The release steps in `AGENTS.md` say the next change upgrades this
repository's own toolkit to it.

## What Changes

- `agent-toolkit.py upgrade v0.10.0`, started from a clone of the tag: the manifest pins `v0.10.0`, the lock
  records the commit and hashes, and the generated files carry the new version. The installed `security-scan`
  skill gains the `compatibility` field that names its scanners. No file is added or removed.
- A section `## Unreleased` with a line in `CHANGELOG.md`.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
(none)

## Impact

- `.agents/`, `.claude/`, `AGENTS.md`, `CHANGELOG.md`.
- Consumers: none.
