# Tasks

## 1. Upgrade

- [x] 1.1 Run `python agent-toolkit.py upgrade v0.6.0 --dry-run`, then without `--dry-run`.
- [x] 1.2 Check that each generated file differs from before only in its version string.
- [x] 1.3 Add a line under `## Unreleased` in `CHANGELOG.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate upgrade-to-v0-6-0 --strict`. Verify all
  pass, and that `check` reports `v0.6.0`.

## Workflow follow-up

- Review, owner approval, archive, merge.
