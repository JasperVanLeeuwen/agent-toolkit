# Tasks

## 1. Tidy the migrated headings

- [x] 1.1 Write failing tests in `tests/test_plan.py` for the migrated text: the leading title is
  dropped; `##` becomes `###` and `###` becomes `####`; a file whose highest heading is `###` or
  lower is unchanged; levels stop at `######`; a `#` line inside a backtick or tilde fence, and in
  an unclosed fence, is unchanged; a title that is not on the first non-blank line is moved down,
  not dropped; a file that is only a title keeps it as `###`; CRLF input gives the same result;
  `#hashtag` (no space) is not a heading. Update the existing migrate test. Add an install-level
  check in `tests/test_install.py`. Verify they fail.
- [x] 1.2 Implement it in `agent_toolkit/plan.py`. Verify the tests pass.
- [x] 1.3 Update `docs/migrating.md` (what the migration does with headings), add a line under
  `## Unreleased` in `CHANGELOG.md`, and update `docs/roadmap.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate tidy-migrated-headings --strict`.
  Verify all pass.

## Workflow follow-up

- Review, owner approval, archive, merge.
