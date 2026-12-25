# Proposal

## Why

New toolkit items are never selected for a consumer, and nothing tells the consumer they exist: `upgrade`
says only to read the changelog. The next release adds `security-scan`, which the template does not select
either, so most consumers would never hear of it.

## What Changes

- When `install` or `upgrade` brings in another toolkit commit, it asks about each item the toolkit offers
  and the repository does not have yet: skills, instruction fragments, roles and MCP servers. The default is no.
- When nobody can answer (an agent, CI, a pipe), it never waits. It lists the items and tells an agent to
  ask the person it works for, with the option that adds an item.
- New option `--add NAME` on both commands selects an item in the manifest and installs it in the same step.
- An accepted item is written to the manifest without changing the rest of the file. If the install then
  fails, the manifest goes back to what it was.
- The README, the walkthrough and the architecture model describe this.

No item becomes selected by default, and `init`, `check` and the manifest format stay as they are.

## Capabilities

### New Capabilities
- `optional-items`: finding the items a consumer does not select, asking about them, and adding the chosen ones.

### Modified Capabilities
- `consumer-upgrade`: the manifest may also gain chosen items; `--add` is passed on.
- `consumer-install`: `install` may now write chosen items to the manifest, and a dry run does not ask.
- `toolkit-docs`: the Upgrading section explains the question and `--add`.

## Impact

- Code: a new module `agent_toolkit/offer.py`; changes in `install.py`, `upgrade.py`, `manifest.py`
  (adding a name to a list in place) and `source.py` (the handover).
- Docs: `README.md`, `docs/using-the-toolkit.md`, the C4 consumer components and install flow, `CHANGELOG.md`.
- Compatibility: a run in a terminal can now stop to ask. Runs without a terminal never do.
- No new dependency.
