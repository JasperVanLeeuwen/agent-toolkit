# Tasks

## 1. Remove the template

- [x] 1.1 Update the tests first and verify they fail:
  - `tests/test_release.py`: drop `ConsumerWorkflowTemplate`, and have the README Adoption test
    require `check` and forbid `templates/consumer/ci`;
  - `tests/test_migration_docs.py`: forbid `templates/consumer/ci` and `.github/workflows` in the
    guide and in the prompt.
- [x] 1.2 Delete `templates/consumer/ci/agent-toolkit.yml`. Update the README (Principle, Layout,
  Adoption step 5, the plugin paragraph), `docs/migrating.md` (Check and commit, Roll back) and
  `docs/pilot-migration-prompt.md` (step 7). Verify the tests pass.

## 2. Release v0.3.0

- [x] 2.1 Set `pyproject.toml` to `0.3.0`, set the template's `ref` to `v0.3.0`, and run
  `generate`. Pin the prompt to `v0.3.0`. Add a `## v0.3.0` changelog section with a Removed
  entry and a migration note, and update the roadmap. Verify that `validate --strict` passes.
- [x] 2.2 Run `python -m unittest` and `validate --strict` on Windows (3.14 and 3.13) and in
  Docker on Linux (3.11 and 3.14). Run `openspec validate remove-consumer-ci-template --strict`.
  Verify that the `Tested:` line matches.

## Workflow follow-up

- Merge into `main` and archive.
- Run the suite again on `main`.
- With the owner's approval, push `main`, then tag `v0.3.0` and push the tag.
