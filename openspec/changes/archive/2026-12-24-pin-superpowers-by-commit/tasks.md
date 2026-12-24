# Tasks

## 1. Commit-pinned recommended plugins

- [x] 1.1 Write failing tests in `tests/test_generate.py`:
  - a `ref` that is a tag, a branch, an abbreviated SHA or an uppercase SHA exits 2, writes
    nothing, and the message names the entry and the rule;
  - the fixtures use a full SHA.

  Verify they fail.
- [x] 1.2 Validate `ref` in `recommended_plugins()`. Set the Superpowers pin in `pyproject.toml`
  to the commit `v7.1.0` points at, with a comment naming the tag, and run `generate`. Verify the
  tests pass and `adapters/claude/settings.json` carries the SHA.

## 2. Notes

- [x] 2.1 Update the Superpowers section and the snippet in `adapters/claude/README.md`: the
  commit pin, the tag it comes from, Claude Code v2.1.324 or later, how to move the pin, and a
  `Docs checked:` date. Add a Changed line with a migration note to `CHANGELOG.md`, and the
  change to `docs/roadmap.md`. Verify `validate` passes.

## 3. Evidence

- [x] 3.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate pin-superpowers-by-commit --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive, merge.
