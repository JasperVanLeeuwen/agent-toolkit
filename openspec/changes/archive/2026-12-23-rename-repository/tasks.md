# Tasks

## 1. Rename

- [x] 1.1 Write a failing test in `tests/test_release.py`: no tracked file outside
  `openspec/changes/` (archived and active change records) and `CHANGELOG.md` names `JasperVanLeeuwen/coding`, and the
  template's `source` is the new URL. Verify it fails.
- [x] 1.2 Replace the old name in the template, `pyproject.toml`, the README, `adapters/claude/README.md`,
  `docs/migrating.md` and `docs/pilot-migration-prompt.md`. Run `python agent-toolkit.py generate`.
  Verify the test passes and `adapters/claude/settings.json` names the new repository.
- [x] 1.3 Add a Changed line with the migration note to `CHANGELOG.md`, and the change to
  `docs/roadmap.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate rename-repository --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive, merge, then point `origin` at the new URL and push `main`.
