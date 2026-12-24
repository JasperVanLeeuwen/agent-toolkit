# Tasks

## 1. The decision

- [ ] 1.1 Extend the ADR test in `tests/test_release.py` with 0005 and its four alternatives. Verify it fails.
- [ ] 1.2 Write `docs/adr/0005-run-only-approved-sources.md`. Verify the test passes.

## 2. Deciding whether a source is approved

- [ ] 2.1 Write failing tests in `tests/test_approval.py`: the template's source, the started copy's folder, a value in the global configuration, near misses, case on Windows, a value only in the repository's configuration, a folder inside the consumer repository, and the message for ordinary and for odd sources. Verify they fail.
- [ ] 2.2 Write `agent_toolkit/approval.py` and add it to the consumer-commands component diagram. Verify the tests and `tests/test_architecture.py` pass.

## 3. Refusing in the commands

- [ ] 3.1 Give `tests/consumer.py` a temporary global git configuration that approves its toolkit. Verify the existing suite still passes, before the commands change.
- [ ] 3.2 Write failing tests with a toolkit whose launcher writes a file when it runs: `check`, `install` and `upgrade` exit 2 for an unapproved source, the file is not written, nothing lands in the cache and no file in the consumer changes; a fork with the original template completes after approval. Verify they fail.
- [ ] 3.3 Call the check at the start of `open_toolkit()`, and accept a handover. Verify the tests pass.

## 4. init

- [ ] 4.1 Write failing tests in `tests/test_init.py` for the note with another source and its absence without one, then implement it. Verify the tests pass.

## 5. Docs

- [ ] 5.1 Write a failing test in `tests/test_release.py` for the README text. Update the README, `docs/migrating.md`, `docs/using-the-toolkit.md` and `docs/architecture/c4-containers.md`. Verify the tests pass.
- [ ] 5.2 Add the `Security` entry with migration steps to `CHANGELOG.md`, replace the warning that the `run-git-from-path` entry gives about `.agents/toolkit.json`, and add a row to `docs/roadmap.md`. Verify `tests/test_release.py` passes.

## 6. Evidence

- [ ] 6.1 Run the security review's attack against this branch and against `v0.6.0`: a manifest and lock that name a toolkit whose launcher writes a file. Verify that only `v0.6.0` writes it.
- [ ] 6.2 Run `python -m unittest`, `validate --strict`, `check` and `openspec validate approve-toolkit-sources --strict`, and the tests on Linux with Python 3.11. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
