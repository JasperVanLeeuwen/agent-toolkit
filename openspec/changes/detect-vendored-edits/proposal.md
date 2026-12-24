# Proposal

## Why

Vendored files must not be edited in place unless the edit is listed in the entry's
`localChanges`. Nothing enforces that: `validate` checks the entry's fields and license file but
cannot see an edit, and `vendor update` only shows one when it undoes it. A silent edit to a
vendored skill reaches every consumer at the next release. Listed as a known gap in
`docs/roadmap.md`.

## What Changes

- Each entry in `vendor/vendor.json` gets `files`: every vendored file's path, relative to the
  entry's `path`, mapped to its SHA-256 (text hashed with LF line endings, as `check` does).
- `vendor add` and `vendor update` write `files` from the upstream files they put in place.
- `validate` requires `files` and reports an error naming every file that was changed, added or
  removed since they were recorded, with what to do about it.
- New `vendor record <name>`: after a deliberate edit that is listed in `localChanges`, it records
  the files as they now are, and the listing as `recordedLocalChanges`. It refuses while
  `localChanges` is empty or unchanged since the last record.
- `vendor/vendor.json`: the `c4-architecture` entry gets its `files`, written by `vendor update`
  to the commit it is already at, which also proves the folder still matches upstream.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `vendored-content`: two new requirements: entries record file hashes, and `vendor record`
  records a deliberate change.
- `toolkit-validation`: `files` is a required field, and the files must match it.

## Impact

- `agent_toolkit/vendor.py`, `agent_toolkit/validate.py`, `agent_toolkit/textfiles.py`;
  `vendor/vendor.json`; tests in `tests/test_vendor.py`, `tests/test_validate.py` and
  `tests/test_seed_content.py`; the maintainer-commands component diagram; `README.md`,
  `AGENTS.md` (commands table), `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers: none. `vendor` and `validate` run only in the toolkit repository.
