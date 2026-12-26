# Proposal

## Why

`docs/pilot-migration-prompt.md` was written for one repository, whose migration is done. It is still pinned to
every release, but another repository cannot use it: it assumes OpenSpec, rules in `CLAUDE.md` only, and hand
copies of one named skill. The owner chose to turn it into a general prompt instead of retiring it.

## What Changes

- `docs/pilot-migration-prompt.md` becomes `docs/migration-prompt.md`. Its prompt:
  - sends a repository that already has `.agents/toolkit.json` to `upgrade`;
  - finds the starting state with the guide's inventory instead of naming one;
  - plans as an OpenSpec change where the repository uses OpenSpec, and as a written plan elsewhere;
  - uses `--adopt <name>` for each hand copy found, and `--migrate-claude-md` only when `CLAUDE.md` has content;
  - asks the owner which optional items to add;
  - keeps what worked: pinned to the release, two stops for the owner, evidence at the end, no merge or push.
- The README's Adoption section and the opening of `docs/migrating.md` link to it. Nothing did before.
- `docs/migrating.md` also covers a `CLAUDE.md` that has both content and the import, ignored files, and rules that
  `AGENTS.md` already had.
- `tests/test_migration_docs.py`, the roadmap and the changelog follow.

Decisions:
- **Renamed, without a copy at the old path.** Nothing in the repository linked to the old file, and released
  tags keep it.
- **The guide stays the procedure.** The prompt gives the order, the stops and the evidence, so the two cannot
  drift apart on details.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `migration-guide`: the four pilot prompt requirements become requirements for a general prompt, and the docs
  link to it.

## Impact

Docs, their spec and their tests. No code and no distributed content. Consumers: nothing to do.
