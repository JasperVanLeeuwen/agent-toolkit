# Proposal

## Why

`adapters/claude/settings.json` enables both the toolkit's own plugin
(`team-workflow@agent-toolkit`) and Superpowers. A consumer that installs copies with the
`claude` target, which is the route the notes recommend, gets every toolkit skill twice if it
pastes that file. The notes say not to use both, yet they tell repositories to paste the whole
snippet, and `docs/migrating.md` sends consumers to it. A consumer reported working out a
Superpowers-only snippet by hand.

## What Changes

- `generate` also writes `adapters/claude/settings-recommended.json`, but only when
  `recommended-plugins` has entries. It holds only those plugins' marketplaces and
  `enabledPlugins` entries, with the same pins.
- `validate` reports that file when it is missing or stale, as it does the other generated files.
- The Claude notes, the README and the migration guide say which snippet to paste:
  `settings-recommended.json` in a repository that installs the toolkit, and `settings.json`
  only where the plugin is the delivery route.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `claude-plugin`: a new requirement for the recommended-only snippet.
- `toolkit-validation`: the generated-files check covers the new file.
- `adapter-notes`: the Claude notes say which snippet fits which delivery route.

## Impact

- `agent_toolkit/generate.py`, the new generated `adapters/claude/settings-recommended.json`,
  `tests/test_generate.py`, `tests/test_validate.py`, `adapters/claude/README.md`, `README.md`,
  `docs/migrating.md`, the generated-files rule in `AGENTS.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers who install the toolkit: replace the pasted entries with the new snippet, which
  removes the duplicate `team-workflow` plugin.
