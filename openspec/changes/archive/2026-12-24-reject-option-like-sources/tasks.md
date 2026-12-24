# Tasks

## 1. Refuse option-like sources

- [x] 1.1 Write failing tests:
  - `tests/test_manifest.py`: a source starting with `-` is a usage error naming `source`;
  - `tests/test_source.py`: `resolve()` with such a source raises a usage error, and git is never
    called (patch `subprocess.run`);
  - `clone` and `fetch` receive `--` immediately before the source (capture the git arguments).

  Verify they fail.
- [x] 1.2 Add the check in `manifest.py` and in `source.py` (`_bare_repo`, through which every
  fetch passes), and add `--` in `clone` and `fetch`. Verify the tests pass.
- [x] 1.3 Add a `Security` line under `## Unreleased` in `CHANGELOG.md`, and the change to
  `docs/roadmap.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate reject-option-like-sources --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive, merge.
