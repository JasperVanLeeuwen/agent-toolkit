# Proposal

## Why

The GitHub repository moved from `JasperVanLeeuwen/coding` to `JasperVanLeeuwen/agent-toolkit`.
GitHub redirects the old URL for now. But the redirect breaks if a new repository ever takes the
old name, and the toolkit's own docs and templates should name the real home.

## What Changes

- `templates/consumer/toolkit.json`: `source` becomes `https://github.com/JasperVanLeeuwen/agent-toolkit.git`.
- `pyproject.toml`: `repository` becomes `JasperVanLeeuwen/agent-toolkit`. `generate` rewrites
  `adapters/claude/settings.json` to match.
- The README, the Claude adapter notes, `docs/migrating.md` and the pilot prompt name the new
  repository.
- A test fails when any current file other than the changelog and archived changes names the old
  repository.
- Not changed: archived OpenSpec changes and released changelog sections (history), the plugin
  name `team-workflow`, and the marketplace name `agent-toolkit`.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
(none: no requirement names the repository; `skip_specs` is set)

## Impact

- Consumers: optional. Their manifest's old `source` still works through GitHub's redirect. To
  move, set `source` to the new URL and run `install`. The lock records the source, so `check`
  asks for `install` until then.
