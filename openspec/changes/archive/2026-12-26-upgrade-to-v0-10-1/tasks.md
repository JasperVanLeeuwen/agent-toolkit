# Tasks

## 1. Upgrade

- [x] 1.1 Run `upgrade v0.10.1 --dry-run`, then without `--dry-run`. Verify that it prints no needs, because those did not change.
- [x] 1.2 Check that the generated files differ from before only in their version string and in the new line of `security-scan`.
- [x] 1.3 Add a line under `## Unreleased` in `CHANGELOG.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and
  `openspec validate upgrade-to-v0-10-1 --strict`. Verify all pass, and that `check` reports `v0.10.1`.

## Workflow follow-up

- Review, the installed `ready` script, then archive and merge once the owner approves.
