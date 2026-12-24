# Proposal

## Why

`v0.7.0` is tagged and pushed. The release steps in `AGENTS.md` say the next change upgrades this
repository's own toolkit to it. The release also ships two skills, `ready` and `bigfoot`, that this
repository does not select yet, so contributors here do not work with what consumers get.

## What Changes

- `.agents/toolkit.json` selects `ready` and `bigfoot` next to `c4-architecture`. `.agents/ready.json`
  exists already.
- `python agent-toolkit.py upgrade v0.7.0`: the manifest pins `v0.7.0`, the lock records its commit and
  hashes, and the generated files carry the new version. Six files are new, three for each target. The
  managed `AGENTS.md` block gains the rules about `ready` and bigfoot, and the `reviewer` brief starts
  with `ready`.
- `AGENTS.md` names the two skills among the installed copies.
- A line under `## Unreleased` in `CHANGELOG.md`.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
(none)

## Impact

- `.agents/`, `.claude/`, `AGENTS.md`, `CHANGELOG.md`.
- Consumers: none.
- Everyone who works here with a toolkit copy older than `v0.7.0` for the hook or for `check` should
  replace it; `check` from this working tree is up to date.
