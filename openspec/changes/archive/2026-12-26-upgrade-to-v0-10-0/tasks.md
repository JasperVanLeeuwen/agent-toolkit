# Tasks

## 1. Upgrade

- [x] 1.1 Run `upgrade v0.10.0 --dry-run`, then without `--dry-run`. Verify that it tells once what `security-scan` needs.
- [x] 1.2 Check that the generated files differ from before only in their version string and in the `compatibility` field.
- [x] 1.3 Add a line under `## Unreleased` in `CHANGELOG.md`.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and
  `openspec validate upgrade-to-v0-10-0 --strict`. Verify all pass, and that `check` reports `v0.10.0`.

## Workflow follow-up

- Review, the installed `ready` script, then archive and merge once the owner approves.
