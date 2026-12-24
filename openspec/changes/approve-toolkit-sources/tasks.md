# Tasks

## 1. The decision

- [x] 1.1 Extend the ADR test in `tests/test_release.py` with 0005 and its alternatives: an approval file of our own, only the started copy's source, never running the pinned release's code, asking on the terminal. Verify it fails.
- [x] 1.2 Write `docs/adr/0005-run-only-approved-sources.md`. Verify the test passes.

## 2. Fetching exactly what was named

- [x] 2.1 Write failing tests in `tests/test_source.py`: a folder in the current folder named like an SSH address is not used (skipped on Windows, which cannot hold the name) and git's clone and fetch start in the cache folder (every system); a cache inside the repository is refused, relative, from `--cache-dir`, and from a subfolder; a commit only on `refs/remotes/pr/1` of a local source is refused, also with a cache that already holds it. Verify they fail.
- [x] 2.2 Implement them in `agent_toolkit/source.py`. Verify the tests and `tests/test_vendor.py` pass.

## 3. Deciding whether a source is approved

- [x] 3.1 Write failing tests in `tests/test_approval.py`: the template's source, no template, the started copy's folder, a value in the global configuration and in a file it includes, a git error, near misses, case on Windows, a relative value, a value only in the repository's configuration, folders inside the repository (from a subfolder and through a link too), `file://`, a network path that is never resolved, and the message for ordinary sources, odd ones and look-alike letters. Verify they fail.
- [x] 3.2 Write `agent_toolkit/approval.py` and add it to the consumer-commands component diagram. Verify the tests and `tests/test_architecture.py` pass.

## 4. Refusing in the commands

- [x] 4.1 Make `tests/consumer.py` set `GIT_CONFIG_GLOBAL` in `os.environ` to a temporary file that approves its toolkit, and do the same for the tests in `tests/test_source.py` that call `open_toolkit()`. Verify the existing suite still passes, before the commands change.
- [x] 4.2 Write failing tests with a toolkit whose launcher writes a file when it runs: `check`, `install` and `upgrade` exit 2 for an unapproved source, the file is not written, the cache stays empty and no file in the consumer changes; an approved source works in two consumers; a fork with the original template completes after approval; an ordinary copy with `AGENT_TOOLKIT_HANDOVER` set to the lock's commit, or to anything else, is refused. Verify they fail.
- [x] 4.3 Call the check at the start of `open_toolkit()`, and accept a handover only in the snapshot it names. Verify the tests pass.

## 5. init

- [x] 5.1 Write failing tests in `tests/test_init.py` for the note with another source, for a source inside the repository, and for no note without `--source`, then implement it. Verify the tests pass.

## 6. Docs

- [x] 6.1 Write a failing test in `tests/test_release.py` for the README text. Update the README, `docs/using-the-toolkit.md`, `docs/architecture/c4-containers.md`, the scratch-consumer row in `AGENTS.md`, and in `docs/migrating.md` the passage "The hook runs the toolkit the branch names", keeping its advice about `.githooks/`. Verify the tests pass.
- [x] 6.2 Add the `Security` entry with migration steps (forks, CI, a cache inside the checkout, replacing the started copy, emptying the cache) to `CHANGELOG.md`, replace the warning that the `run-git-from-path` entry gives about `.agents/toolkit.json`, and add a row to `docs/roadmap.md`. Verify `tests/test_release.py` passes.

## 7. Evidence

- [x] 7.1 Run four attacks against this branch and against `v0.6.0`, each with a launcher that writes a file: another source in manifest and lock; a folder named like an SSH address (on Linux); a prepared cache inside the repository; an unpublished commit in a local clone. Verify that only `v0.6.0` writes it.
- [x] 7.2 Run `python -m unittest`, `validate --strict`, `check` and `openspec validate approve-toolkit-sources --strict`, and the tests on Linux with Python 3.11. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
