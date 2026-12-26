# Tasks

## 1. What consumers and contributors are told

- [x] 1.1 Write failing tests in `tests/test_release.py` for `compatibility` in "Adding a skill" and for the
  docs saying that no MCP servers ship. Verify they fail.
- [x] 1.2 Edit `README.md`, `docs/migrating.md` and `mcp/README.md`. Verify the tests pass.

## 2. Corrections

- [x] 2.1 `openspec/config.yaml`: name the three evidence commands in the tasks rule.
- [x] 2.2 `AGENTS.md`, outside the managed block: `validate --strict`.
- [x] 2.3 The hook in the README's layout and `c4-containers.md`; `names.py` in
  `c4-components-consumer-commands.md`.
- [x] 2.4 Changelog line and roadmap row.

## 3. Evidence

- [x] 3.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate close-docs-gaps --strict`. Verify all pass.

## Workflow follow-up

- Review, owner review, archive, merge.
