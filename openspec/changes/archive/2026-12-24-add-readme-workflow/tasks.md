# Tasks

## 1. Workflow section

- [x] 1.1 Write failing tests in `tests/test_release.py`: Workflow is the fifth README section,
  and it names `upgrade`, `check`, `worktree`, the three roles, the toolkit as the place to fix a
  generated file, and the managed block. Verify they fail.
- [x] 1.2 Add `## Workflow` to `README.md` after `## Upgrading`. Verify the tests pass.
- [x] 1.3 Add a Changed line to `CHANGELOG.md` under `## Unreleased`, and the change to
  `docs/roadmap.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate add-readme-workflow --strict`. Verify all three pass.
