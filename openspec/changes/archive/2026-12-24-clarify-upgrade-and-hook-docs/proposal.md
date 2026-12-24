# Proposal

## Why

A consumer that upgraded from v0.3.0 to v0.4.0 reported gaps in the docs:
- `docs/migrating.md` assumes a hand-written setup, and nothing at its start sends a repository
  that is already on the toolkit to `upgrade`.
- Nothing lists what an upgrade leaves to the person.
- Repository notes that list generated files go stale.
- The hook docs say nothing about:
  - worktrees whose branch has no hook;
  - restarting programs after `setx`;
  - the fact that the hook runs the toolkit commit the branch's manifest and lock name.
- `decisions-and-changelog` doesn't say who creates `CHANGELOG.md` and `docs/adr/`.
- `git` doesn't say that a repository may keep its worktrees somewhere else.

## What Changes

- `docs/migrating.md`:
  - its opening sends a repository that already has `.agents/toolkit.json` to the README's
    Upgrading section;
  - the hook paragraph covers the worktree, restart and trust caveats;
  - it points repository notes at the lock;
  - it says how to keep worktrees elsewhere through Conventions.
- `README.md` Upgrading: a list of what an upgrade leaves to the person:
  - newly shipped opt-in items to add to the manifest;
  - a changed hook template to copy again;
  - Claude snippets to paste again;
  - repository notes that should point at the lock instead of listing generated files.
- `templates/consumer/hooks/pre-push` header: keep the file LF.
- `templates/consumer/AGENTS.md`: the Commands comment says not to list generated files, and to
  point at `.agents/toolkit.lock.json` instead.
- `instructions/decisions-and-changelog.md`: `install` creates neither `CHANGELOG.md` nor
  `docs/adr/`; the first change that needs one creates it.
- `instructions/git.md`: worktrees go outside the repository unless the repository's Conventions
  name another place, such as a git-ignored folder an agent tool creates.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `migration-guide`: an upgrade pointer, and the hook caveats.
- `toolkit-docs`: what an upgrade leaves to the person.
- `seed-content`: when the changelog and ADR folder are created; the worktree place can be set in
  Conventions; the template's note on generated files.

## Impact

- Docs and distributed text only. No code changes.
- Tests: `tests/test_migration_docs.py`, `tests/test_release.py` and `tests/test_seed_content.py`.
- Consumers: the new `git` and `decisions-and-changelog` lines arrive with `install`. Nothing to do.
