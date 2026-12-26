# Proposal

## Why

`install --adopt <name>` deletes files that are not the toolkit's. It cleans `<skill root>/<name>` for every
adopted name, also when the name is a role or an MCP server. Reproduced on 2026-12-26: a consumer with its own
skill `.claude/skills/reviewer/` and a hand copy of the role `.claude/agents/reviewer.md` runs
`install --adopt reviewer`; the role is replaced and the consumer's skill is gone.

## What Changes

- Adopting a role or MCP server no longer removes any file in a skill folder. That includes a hand-edited
  file of a deselected skill with the same name: `install` stops on it, as it does without `--adopt`.
- Adopting a skill still removes the extra files in that skill's folder, but only for the manifest's targets.
  A folder of that name in a skill root that is not a target is left alone.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `consumer-install`: a new requirement says which files `--adopt` may remove, and "Removal of
  deselected items" points to it.

## Impact

- `decide()` in `agent_toolkit/install.py`; `tests/test_install.py` and `tests/test_mcp_install.py`;
  `docs/architecture/c4-components-consumer-commands.md` (one sentence), `docs/migrating.md`, `CHANGELOG.md`.
- Consumers: `--adopt` removes less, from the release they pin onwards. A repository that pins an older
  release keeps the bug until it upgrades.
