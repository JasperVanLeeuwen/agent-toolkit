# Proposal

## Why

`v0.6.0` is tagged and pushed. The release steps in `AGENTS.md` say the next change upgrades this
repository's own toolkit to it, so the installed copies and the managed block come from the
current release.

## What Changes

- `python agent-toolkit.py upgrade v0.6.0`: `.agents/toolkit.json` pins `v0.6.0`, the lock records
  its commit and hashes, and the managed `AGENTS.md` block and the 16 marked generated files (the
  role briefs and the `c4-architecture` skill under `.agents/` and `.claude/`) carry the new
  version in their markers; the two unmarked `LICENSE` copies are unchanged. Their content is otherwise unchanged: `v0.6.0` changed code, not distributed content.
- A line under `## Unreleased` in `CHANGELOG.md`.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
(none)

## Impact

- `.agents/toolkit.json`, `.agents/toolkit.lock.json`, the generated files, `CHANGELOG.md`.
- Consumers: none.
