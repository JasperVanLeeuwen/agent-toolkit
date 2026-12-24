# Tasks

## 1. Record hashes in add and update

- [x] 1.1 Write failing tests in `tests/test_vendor.py`: `vendor add` writes `files` with a
  `sha256:` hash per file (LF hashing for a CRLF upstream file); `vendor update` writes the new
  hashes; an entry without `files` gets them from an update to its own commit, with no vendored
  file written. Verify they fail.
- [x] 1.2 Add `textfiles.folder_hashes()` and write `files` in `vendor.py`. Verify the tests pass.

## 2. vendor record

- [x] 2.1 Write failing tests: a listed edit is recorded and named; an unlisted edit is refused
  with exit 1 and nothing written; matching files say nothing to record; an unknown name exits 2;
  `vendor record --help` works. Verify they fail.
- [x] 2.2 Implement `vendor record`. Verify the tests pass.

## 3. validate

- [x] 3.1 Write failing tests in `tests/test_validate.py`: missing or malformed `files` is an
  error naming `vendor update`; an edited, an added and a removed file are each named; the advice
  differs with and without `localChanges`; a CRLF copy is clean. Update the valid entry fixture.
  Verify they fail.
- [x] 3.2 Implement the checks in `validate.py`. Verify the tests pass.

## 4. This repository

- [x] 4.1 Run `python agent-toolkit.py vendor update c4-architecture --commit <recorded commit>`
  and check that it changes only `vendor/vendor.json`. Update `tests/test_seed_content.py`.
- [x] 4.2 Update the maintainer-commands component diagram, `README.md`, the commands table in
  `AGENTS.md`, `CHANGELOG.md` and `docs/roadmap.md`.

## 5. Evidence

- [x] 5.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate detect-vendored-edits --strict`.
  Verify all pass.

## Workflow follow-up

- Review, owner approval, archive, merge.
