# Proposal: add the migration guide and release v0.2.0

## Why

`v0.1.0` is released, but no repository uses it yet. Moving one is not just running `install`.
Its existing rules in `CLAUDE.md`, its hand copies of skills and its OpenSpec files each need a
decision. Nobody should have to work those out again for each repository.

The first consumer is the pilot web app. Its agent needs a prompt that it can follow inside that
repository, under that repository's own rules. This repository's sessions never edit the pilot.

The pilot's `CLAUDE.md` includes Superpowers rules. The owner chose to migrate it onto the
`superpowers` fragment from the `add-superpowers-guidance` change, so the guide targets the
release that ships that fragment: `v0.2.0`.

Separately, `v0.1.0` was tagged after a local test run, because the repository has no CI. The
owner chose to make a local run the release rule and to drop the toolkit's CI workflow.

## What Changes

- **`docs/migrating.md`**: how to move a repository from hand-written agent setup to an installed
  toolkit. It is written for whoever migrates a repository, a person or an agent. It covers:
  - an inventory before you start;
  - working in a branch;
  - `init` and choosing the selections;
  - sorting the old `CLAUDE.md` content: covered by a fragment, a repository fact, or a
    repository rule;
  - moving Superpowers rules onto the `superpowers` fragment;
  - replacing hand copies of skills with `--adopt`;
  - leaving OpenSpec's files alone;
  - MCP servers;
  - `check` and the consumer CI template;
  - a checklist that no rule was lost, and how to roll back.
- **`docs/pilot-migration-prompt.md`**: a ready-to-paste prompt for the pilot's agent, pinned to
  `v0.2.0`. It names what the pilot is known to have:
  - all its rules in `CLAUDE.md`, Superpowers rules included;
  - hand copies of `c4-architecture` in both skill folders;
  - seven OpenSpec skills and `.openspec-target`;
  - its rule that the migration is an OpenSpec change in a worktree there.

  The agent stops before merging, and before anything else that is hard to undo.
- **Release rule**:
  - A release is tagged after `python -m unittest` and `validate --strict` pass locally on every
    system and Python available, including Python 3.11.
  - The changelog entry records where it was tested and names what was not.
  - `.github/workflows/ci.yml` and its tests are removed. The consumer CI template stays: it is
    for consumer repositories.
- **Release `v0.2.0`**:
  - It contains `add-superpowers-guidance`, which must be merged first, and this change.
  - Version `0.2.0`, the manifest template at `v0.2.0`, and `generate` run again.
  - A changelog entry with its test record.
  - The tag is pushed only with the owner's approval.
- **Docs that follow from these changes**:
  - the roadmap: `v0.1.0` published, known gaps updated;
  - the release rule in `AGENTS.md`;
  - the README's Development section;
  - ADR 0002's note about CI.

## Capabilities

### New Capabilities

- `migration-guide`: the migration guide, and the pilot prompt that stays pinned to the current
  release.

### Modified Capabilities

- `toolkit-release`: the CI requirement and the CI-based tagging rule are removed. They are
  replaced by tagging after a recorded local run, and a changelog record of where each release
  was tested.

## Impact

- **New files**: `docs/migrating.md`, `docs/pilot-migration-prompt.md`, and
  `tests/test_migration_docs.py`.
- **Removed**: `.github/workflows/ci.yml`, and the `ToolkitWorkflow` tests in
  `tests/test_release.py`.
- **Changed**:
  - `tests/test_release.py`, which gains the test-record check;
  - `CHANGELOG.md`, which gains a test record for `v0.1.0` and the `v0.2.0` entry;
  - `docs/roadmap.md`, `AGENTS.md`, `README.md` and `docs/adr/0002-python-standard-library-only.md`;
  - `pyproject.toml`, `templates/consumer/toolkit.json`, and the generated Claude files.
- **Order**: this change starts only after `add-superpowers-guidance` is merged into `main`. Its
  worktree is then rebased onto `main`.
- **Outside the repo**: pushing `main` and the `v0.2.0` tag, both only with approval. The pilot
  repository is never touched from here.
- **Code**: no change to `agent_toolkit/`.
