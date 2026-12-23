# Tasks

## 1. Precondition

- [x] 1.1 Check that `add-superpowers-guidance` is merged into `main`: `git branch --merged main`
  lists it, and `main` has `instructions/superpowers.md`. If it is not merged, stop and ask the
  owner. When it is, rebase this worktree onto `main`, then run `python -m unittest` and
  `validate --strict` and verify both pass.

## 2. Release rule

- [x] 2.1 Write a failing test in `tests/test_release.py`: the changelog section for the
  `pyproject.toml` version has a `Tested:` line. Verify it fails.
- [x] 2.2 Make the test pass and finish the rule change. Verify the tests and `validate --strict`
  pass. The changes:
  - add `v0.1.0`'s `Tested:` line to `CHANGELOG.md`;
  - remove `.github/workflows/ci.yml` and the `ToolkitWorkflow` tests;
  - update the release rule in `AGENTS.md` and the layout line for `.github/`;
  - update the README's Development section and ADR 0002's CI note.

## 3. Migration guide

- [x] 3.1 Write failing tests in `tests/test_migration_docs.py` for `docs/migrating.md`:
  - the nine sections, in order (hand copies before sorting: the one `install` run needs both`n    `--adopt` and `--migrate-claude-md`);
  - the fragment table names every file in `instructions/`;
  - the guide mentions `--migrate-claude-md`, `--adopt`, `git diff --no-index`, the OpenSpec
    `git diff --stat` proof, `templates/consumer/ci/agent-toolkit.yml` and `check`;
  - every `agent-toolkit.py <command> --option` it uses appears in that command's `--help`.

  Verify the tests fail.
- [x] 3.2 Write `docs/migrating.md` (design D3, D4 and D5) and link it from the README's Adoption
  section. Verify the tests pass.

## 4. Pilot prompt

- [x] 4.1 Write failing tests in `tests/test_migration_docs.py` for
  `docs/pilot-migration-prompt.md`:
  - exactly one fenced block;
  - every `vX.Y.Z` in it equals `v<project.version>`;
  - it names: worktree, OpenSpec change, `docs/migrating.md`, `CLAUDE.md`, Superpowers and the
    `superpowers` fragment, `c4-architecture` in `.claude/skills/` and `.agents/skills/`,
    `--adopt c4-architecture`, `.openspec-target`, the seven OpenSpec skill names, `check`;
  - it has a stop-for-approval line covering merge, push and deletion.

  Verify the tests fail.
- [x] 4.2 Write `docs/pilot-migration-prompt.md` (design D1 and D2). Verify the tests pass.
- [x] 4.3 Dry run the guide by hand in a scratch copy of a pilot-shaped repository, against a
  local clone of this branch. The repository has:
  - a `CLAUDE.md` with test, Superpowers and repository rules;
  - hand copies of `c4-architecture` in both folders, one of them edited;
  - the seven OpenSpec skill folders and `.openspec-target`.

  Verify that each command in the guide works as written. Verify that the OpenSpec proof prints
  nothing and that `check` passes. Fix the guide where it is wrong.

## 5. Release v0.2.0

- [x] 5.1 Make the release changes, then verify that `validate --strict` passes and that
  `claude plugin validate .` shows no new warnings:
  - set `pyproject.toml` to `0.2.0`, set the template's `ref` to `v0.2.0`, and run `generate`;
  - move `## Unreleased` to `## v0.2.0 - <date>`, adding this change's lines;
  - mark `add-superpowers-guidance` and this change done in the roadmap, record `v0.1.0` as
    published, and update the known gaps.
- [x] 5.2 Run `python -m unittest` and `validate --strict` on Windows (3.14 and 3.13) and in
  Docker on Linux (3.11 and 3.14). Run `openspec validate add-migration-guide --strict`. Write
  the results into the `v0.2.0` `Tested:` line, naming macOS and Windows 3.11 as not run.

## Workflow follow-up

- Review, then merge into `main`, archive and sync the specs.
- Run the full suite again on the merged `main`, on every available system.
- With the owner's approval, push `main`, then tag `v0.2.0` and push the tag. Never move it.
- Hand the owner the pilot prompt. It runs in the pilot repository, never from here.
