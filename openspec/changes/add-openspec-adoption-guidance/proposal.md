# Proposal

## Why

The toolkit assumes a repository's OpenSpec specs already exist. A repository that adopts OpenSpec
late gets no guidance, so an agent may bulk-convert its code and documentation into specs. That
turns bugs and accidents into requirements, in more text than anyone reviews.

## What Changes

- `instructions/openspec.md`: what a missing spec means, specify what a change touches, no bulk
  conversion unless the person asks for it, and one home for each rule.
- `docs/migrating.md`: a last section, "Starting OpenSpec in an existing project", with the
  one-time decisions: start with empty specs, what goes where, which areas to backfill and how, and
  when a full conversion makes sense. The opening and "Leave OpenSpec alone" link to it, and the
  fragment table's `openspec` row covers the new rules.
- README: the Adoption section links to that section.
- Changelog line and roadmap row.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `seed-content`: the `openspec` fragment says how to work where behaviour has no spec yet.
- `migration-guide`: the guide covers starting OpenSpec in an existing project.

## Impact

- Distributed text: `instructions/openspec.md`. Consumers that select it get it with `upgrade`;
  nothing to do.
- `README.md`, `docs/migrating.md`, `CHANGELOG.md`, `docs/roadmap.md`, and tests in `tests/test_seed_content.py`
  and `tests/test_migration_docs.py`.
- No code change.
