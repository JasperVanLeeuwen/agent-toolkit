# Tasks

## 1. Generate the recommended-only snippet

- [x] 1.1 Write failing tests:
  - `tests/test_generate.py`: with Superpowers recommended, the snippet's exact bytes hold only
    its marketplace and plugin; with nothing recommended, no file is written; a second run changes
    nothing;
  - `tests/test_validate.py`: a missing or stale file is reported with "run `generate`".

  Verify they fail.
- [x] 1.2 Render the file in `generate.py`. Run `python agent-toolkit.py generate`, and verify
  that the tests pass and that `adapters/claude/settings-recommended.json` exists.

## 2. Docs

- [x] 2.1 Say which snippet to paste for each route:
  - `adapters/claude/README.md`;
  - the README's plugin paragraph;
  - `docs/migrating.md` (the Superpowers paragraph);
  - the generated-files rule in `AGENTS.md`.

  Add an Added line with a migration note to `CHANGELOG.md`, and the change to
  `docs/roadmap.md`. Verify `validate` passes.

## 3. Evidence

- [x] 3.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate add-recommended-only-snippet --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive, merge after `pin-superpowers-by-commit`.
