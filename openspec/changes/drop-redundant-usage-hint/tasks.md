# Tasks

## 1. Leave out the redundant pointer

- [x] 1.1 Write failing tests:
  - `tests/test_cli.py`: a `UsageError` raised with `help_hint=False` is printed without
    "Run `agent-toolkit --help` for usage."; a plain `UsageError` still gets it;
  - `tests/test_install.py`: the `CLAUDE.md` refusal does not contain that line.

  Verify they fail.
- [x] 1.2 Add `help_hint` (default true) to `UsageError`, have the CLI honour it, and raise the
  `CLAUDE.md` error with it off. Verify the tests pass.
- [x] 1.3 Add a line under `## Unreleased` in `CHANGELOG.md`, and update `docs/roadmap.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate drop-redundant-usage-hint --strict`.
  Verify all pass.

## Workflow follow-up

- Review, owner approval, archive, merge.
