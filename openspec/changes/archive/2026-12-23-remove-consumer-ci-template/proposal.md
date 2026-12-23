# Proposal: remove the consumer CI template

## Why

The owner doesn't use GitHub Actions. The consumer CI template
(`templates/consumer/ci/agent-toolkit.yml`) is a GitHub Actions workflow, so it would never run
in the owner's repositories. It also can't fetch the private toolkit repository without a token.
Yet the README, the migration guide and the pilot prompt all tell people to add it. `v0.2.0`'s
pilot prompt has the pilot's agent copy it in. This change removes it before the pilot runs.

## What Changes

- **BREAKING (for anyone who copied it)**: remove `templates/consumer/ci/agent-toolkit.yml` and
  its tests. No consumer exists yet.
- **README**, `docs/migrating.md` and `docs/pilot-migration-prompt.md` no longer add a workflow.
  They tell the reader to run `check` before merging, by hand or in a git hook.
- **Release `v0.3.0`**: version, manifest template ref, generated files, and a changelog entry
  with its `Tested:` line. The pilot prompt is pinned to `v0.3.0`.
- **Unchanged**: `check` itself, and the general mentions of CI in the `core` fragment, in
  `check`'s help text and in the ADRs. They describe where checks can run, not a workflow file.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `seed-content`: the consumer CI template requirement is removed.
- `toolkit-docs`: the Adoption section covers `init`, `install` and `check`, and no longer a CI
  template.

## Impact

- **Removed**: `templates/consumer/ci/agent-toolkit.yml`, and `ConsumerWorkflowTemplate` with its
  helpers in `tests/test_release.py`.
- **Changed**:
  - `README.md`, `docs/migrating.md`, `docs/pilot-migration-prompt.md`, `docs/roadmap.md` and
    `CHANGELOG.md`;
  - `tests/test_release.py` and `tests/test_migration_docs.py`;
  - `pyproject.toml`, `templates/consumer/toolkit.json`, and the generated Claude files.
- **Code**: no change to `agent_toolkit/`.
- **Outside the repo**: pushing `main` and the `v0.3.0` tag, both only with the owner's approval.
