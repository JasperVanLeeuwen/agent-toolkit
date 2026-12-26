# Tasks

## 1. The prompt

- [ ] 1.1 Change `tests/test_migration_docs.py` to the general prompt at `docs/migration-prompt.md`, with the
  links to it. Verify the tests fail.
- [ ] 1.2 Rename and rewrite the prompt; link it from the README and the guide. Verify the tests pass.
- [ ] 1.3 Update the Purpose of `openspec/specs/migration-guide/spec.md`, the roadmap and the changelog.

## 2. Evidence

- [ ] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate generalize-migration-prompt --strict`. Verify all pass.

## Workflow follow-up

- Review, owner review, archive, merge.
