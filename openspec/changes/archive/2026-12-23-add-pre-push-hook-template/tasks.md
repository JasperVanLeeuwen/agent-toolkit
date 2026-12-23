# Tasks

## 1. Hook template

- [x] 1.1 Write failing tests in `tests/test_hook_template.py`. With a consumer installed from a
  local toolkit, the hook in `core.hooksPath`, `AGENT_TOOLKIT` set to this repository's launcher
  and `AGENT_TOOLKIT_PYTHON` set to `sys.executable`:
  - a push succeeds;
  - after a hand edit to a generated file, the push fails and shows `check`'s output;
  - with `AGENT_TOOLKIT` unset, the push fails with a message naming it.

  Also test that the file has LF line endings and starts with `#!/bin/sh`. Verify the tests fail.
- [x] 1.2 Write `templates/consumer/hooks/pre-push` and mark it executable
  (`git update-index --chmod=+x`). Verify the tests pass.

## 1b. Review fixes

- [x] 1.3 Failing tests first:
  - `source.git()` ignores an inherited `GIT_DIR` and `GIT_WORK_TREE` (`tests/test_source.py`);
  - a push from a linked worktree succeeds and leaves the consumer's refs unchanged;
  - an unusable `AGENT_TOOLKIT_PYTHON` refuses the push with a message naming it.

  Then drop the repository variables in `source.git()` and make the hook fail on a bad
  `AGENT_TOOLKIT_PYTHON`. Verify the tests pass.

## 2. Docs

- [x] 2.1 Show the hook install steps in the README's step 5 and in the "Check and commit"
  section of `docs/migrating.md`. Add an Added line with an opt-in note to `CHANGELOG.md`, and the
  change to `docs/roadmap.md`. Verify `validate` passes.

## 3. Evidence

- [x] 3.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate add-pre-push-hook-template --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive on the branch, and merge when the owner asks.
