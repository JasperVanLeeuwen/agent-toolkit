# Tasks

## 1. Our own git calls

- [x] 1.1 Write failing tests in `tests/test_source.py`, running the launcher in a process of its own: a planted git in the current folder, `.` and an empty entry on PATH, no git on PATH. Verify that the planted ones fail.
- [x] 1.2 Find git's full path in `agent_toolkit/source.py`. Verify the tests pass.

## 2. Pinned releases

- [x] 2.1 Write a failing test in `tests/test_handover.py` (Windows only): a pinned launcher that starts `git` by name, in a repository with a planted `git.exe`. Verify it fails.
- [x] 2.2 Set the option for the handover. Verify the test passes.
- [x] 2.3 From the reviews: give git and the handover only the absolute folders on PATH, with failing tests first for relative folders with an older release and for a program that git starts. Verify the tests pass.

## 3. Docs and evidence

- [x] 3.1 Add a `Security` entry with what users must do to `CHANGELOG.md`, and a row to `docs/roadmap.md`. Verify `tests/test_release.py` passes.
- [x] 3.2 Run the original reproduction again. Verify that `check` passes with the planted `git.exe` in place.
- [x] 3.3 Run `python -m unittest`, `validate --strict`, `check` and `openspec validate run-git-from-path --strict`, and the two changed test files on Linux with Python 3.11. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
