# Tasks

## 1. Distributed text

- [x] 1.1 Write failing tests in `tests/test_seed_content.py`:
  - `decisions-and-changelog` says `install` creates neither file and the first change that
    needs one creates it;
  - `git` says Conventions may name another worktree place;
  - the template's comment points at `.agents/toolkit.lock.json`;
  - the hook header says to keep it LF.

  Verify they fail.
- [x] 1.2 Edit `instructions/decisions-and-changelog.md`, `instructions/git.md`,
  `templates/consumer/AGENTS.md` and the hook header. Verify the tests pass, including the
  template install-and-check test.

## 2. Guide and README

- [x] 2.1 Write failing tests:
  - `tests/test_migration_docs.py`: the guide's opening points upgraders to `upgrade` and the
    README's Upgrading section; the hook paragraph covers the relative hooks path, the restart
    after `setx`, trusting the manifest, lock and hook folder, and LF;
  - `tests/test_release.py`: the README's Upgrading section lists the four things left to do.

  Verify they fail.
- [x] 2.2 Write the text, including the guide's notes on the lock and on worktree places. Verify
  the tests pass and `validate` passes.
- [x] 2.3 Add a Changed line with a migration note to `CHANGELOG.md`, and the change to
  `docs/roadmap.md`.

## 3. Evidence

- [x] 3.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate clarify-upgrade-and-hook-docs --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive, merge.
