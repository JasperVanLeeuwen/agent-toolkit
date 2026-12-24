# Tasks

## 1. Upgrade

- [x] 1.1 Select `ready` and `bigfoot`, run `python agent-toolkit.py upgrade v0.7.0 --dry-run`, then without `--dry-run`.
- [x] 1.2 Check that the generated files differ from before only in their version string and in the rules `v0.7.0` changed, and that the new skill files match their sources.
- [x] 1.3 Name the two skills in `AGENTS.md` and add a line under `## Unreleased` in `CHANGELOG.md`.

## 2. Evidence

- [x] 2.1 Run the installed `ready` script, which runs `python -m unittest`, `validate --strict` and `check`, and `openspec validate upgrade-to-v0-7-0 --strict`. Verify all pass, and that `check` reports `v0.7.0`.

## Workflow follow-up

- Review, owner approval, archive, merge.
