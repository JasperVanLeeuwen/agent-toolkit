# Proposal

## Why

The toolkit can install and check content, but it holds none yet. v0.1.0 needs the seed
content consumers will install: tool-neutral workflow instructions, a reviewer role brief,
the third-party `c4-architecture` skill, and the templates `install` and the migration guide
rely on. Vendored skills also need a repeatable way to be brought in and refreshed, with their
provenance and license recorded, so a refresh is a reviewable diff and not a hand copy.

## What Changes

- `vendor add <name>` and `vendor update <name> --commit <ref>`:
  - fetch the upstream repository with git into the per-user cache (the same cache `install` uses);
  - copy the files under the upstream subpath into the vendored folder (default `skills/<name>`),
    replacing what was there, and copy the upstream root license file in when the subpath has none;
  - print what changed: a unified diff on update, the added and removed files, and the first line
    of the license file at the new commit;
  - record the full commit ID, source, subpath and license in `vendor/vendor.json`;
  - refuse to update an entry whose `localChanges` is not empty, unless `--force` is given;
  - `--dry-run` shows the changes without writing them.
- Seed content:
  - `skills/c4-architecture`, vendored from softaworks/agent-toolkit at
    `3027f20f3181758385a1bb8c022d4041dfb4de84` (MIT), with its license file;
  - `instructions/core.md` (always installed), `workflow.md`, `testing.md`, `git.md`,
    `architecture-docs.md` and `openspec.md`, all tool-neutral;
  - `roles/reviewer.md`: what to check, how to rank findings, and the shape of the report;
  - `templates/consumer/AGENTS.md` (with the managed-block markers) and
    `templates/consumer/toolkit.json` (a starting manifest).
- `validate` also checks that:
  - every vendored folder carries a license file;
  - `instructions/core.md` exists once there are instructions;
  - the consumer templates work: the `AGENTS.md` template has one marker pair, and the manifest
    template loads and selects only content that exists.
- Not in this change: Claude plugin manifests, MCP definitions and adapters (Claude adapter
  change); `init`, ADRs, README and CI (release-preparation change).

## Capabilities

### New Capabilities
- `vendored-content`: bringing third-party content in and refreshing it with `vendor add` and
  `vendor update`, and what is recorded about it.
- `seed-content`: the content the toolkit ships in v0.1.0 and the rules that content follows
  (tool-neutral, no consumer-specific facts, Superpowers only in adapter notes).

### Modified Capabilities
- `toolkit-validation`: adds checks for vendored license files, the `core` fragment and the
  consumer templates.

## Impact

- New module `agent_toolkit/vendor.py`; `vendor` registered in `cli.py`; new checks in
  `agent_toolkit/validate.py`.
- New content under `skills/`, `instructions/`, `roles/`, `templates/` and `vendor/`.
- `validate --strict` on this repository now checks real content, so `ThisRepository` tests
  start covering it.
- Network: only `vendor add`/`vendor update` reach upstream, through git. Tests use local repos.
