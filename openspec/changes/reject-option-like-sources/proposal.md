# Proposal

## Why

The toolkit passes a manifest's `source` to `git clone --bare` and `git fetch` as a positional
argument with no `--` in front of it. `absolute_source()` leaves any value containing `://`, or
looking like `user@host:`, unchanged. So a tracked manifest, or `vendor.json`, with a source such as
`--upload-pack=<cmd>://x` would reach git as an option. Found by a consumer's security review.

## What Changes

- The manifest refuses a `source` that starts with `-`. `install`, `check`, `upgrade` and `init`
  exit 2 and name the key.
- The toolkit's git layer refuses such a source too, before any git call. That covers
  `vendor.json`, `vendor --source` and every other caller.
- `git clone` and `git fetch` get `--` before the source, as a second line of defense.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `consumer-manifest`: a new requirement, that a source must not look like an option.
- `toolkit-source`: a new requirement, that a source is never passed to git as an option.

## Impact

- `agent_toolkit/manifest.py` and `agent_toolkit/source.py`; tests in `tests/test_manifest.py`
  and `tests/test_source.py`; a `Security` line in `CHANGELOG.md`; `docs/roadmap.md`.
- Consumers: none, unless their source starts with `-`, and no valid git URL or path does.
