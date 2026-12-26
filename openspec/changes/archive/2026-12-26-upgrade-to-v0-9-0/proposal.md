# Proposal

## Why

`v0.9.0` is tagged and pushed. The release steps in `AGENTS.md` say the next change upgrades this
repository's own toolkit to it.

## What Changes

- `python agent-toolkit.py upgrade v0.9.0`: the manifest pins `v0.9.0`, the lock records the commit and hashes,
  and the generated files carry the new version. The managed block gains the release's rules about adopting
  OpenSpec in an existing project. No file is added or removed, and the release offers no item that this
  repository leaves out.
- A section `## Unreleased` with a line in `CHANGELOG.md`.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
(none)

## Impact

- `.agents/`, `.claude/`, `AGENTS.md`, `CHANGELOG.md`.
- Consumers: none.
- Everyone who works here with an older toolkit copy for the hook should replace it: only a `v0.9.0` copy
  refuses links before it starts the pinned release.
