# Proposal

## Why

`install --migrate-claude-md` pastes the old `CLAUDE.md` under `## Migrated from CLAUDE.md`
exactly as written. Its title (`# My app`) and its sections (`## Rules`) then sit at the same
level as, or above, the section that holds them, so the outline of `AGENTS.md` is wrong until the
reader fixes it by hand. Listed as a known gap in `docs/roadmap.md`.

## What Changes

- A level-1 heading on the old file's first non-blank line is its title, which `AGENTS.md`
  already has: the migration drops it (with the blank lines after it).
- The other headings move down so the highest of them is `###`, below the migrated section.
  None goes below `######`. Headings that are already `###` or lower stay as they are.
- Lines inside fenced code blocks are left alone, so a `# comment` in a shell example is not
  taken for a heading.
- A file that is only a title keeps it, as `### <title>`, so nothing it had is lost.
- `docs/migrating.md` says what the migration does with headings, instead of asking the reader to
  fix them.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `consumer-install`: a new requirement, that the migrated content's title is dropped and its
  headings sit below the migrated section.

## Impact

- `agent_toolkit/plan.py`; tests in `tests/test_plan.py` and `tests/test_install.py`;
  `docs/migrating.md`; `CHANGELOG.md`; `docs/roadmap.md`.
- Consumers: only a repository that runs `--migrate-claude-md` sees a difference. Nothing to do.
