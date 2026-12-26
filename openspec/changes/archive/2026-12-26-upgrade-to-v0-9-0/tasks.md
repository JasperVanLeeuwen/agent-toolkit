# Tasks

## 1. Upgrade

- [x] 1.1 Run `python agent-toolkit.py upgrade v0.9.0 --dry-run`, then without `--dry-run`.
- [x] 1.2 Check that the generated files differ from before only in their version string and in the rules `v0.9.0` changed.
- [x] 1.3 Add a line under `## Unreleased` in `CHANGELOG.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate upgrade-to-v0-9-0 --strict`. Verify all pass, and that `check` reports `v0.9.0`.

## Workflow follow-up

- Review, the installed `ready` script, archive, merge. The owner approved the merge and the push once the review passes.
