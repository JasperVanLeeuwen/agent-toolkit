# Tasks

## 1. Upgrade

- [x] 1.1 Run `python agent-toolkit.py upgrade v0.8.0 --add security-scan --dry-run`, then without `--dry-run`.
- [x] 1.2 Check that the generated files differ from before only in their version string and in the rules `v0.8.0` changed, and that the new skill files match their source.
- [x] 1.3 Name the skill in `AGENTS.md` and add a line under `## Unreleased` in `CHANGELOG.md`.

## 2. Evidence

- [ ] 2.1 Run the installed `ready` script, which runs `python -m unittest`, `validate --strict` and `check`, and `openspec validate upgrade-to-v0-8-0 --strict`. Verify all pass, and that `check` reports `v0.8.0`.

## Workflow follow-up

- Review, owner approval, archive, merge.
