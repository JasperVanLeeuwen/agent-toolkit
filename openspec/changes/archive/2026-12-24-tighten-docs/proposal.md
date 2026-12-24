## Why

Before v0.5.1 the owner asked for every doc to be checked for correctness and trimmed where it is
wordy. Several changes in a row added text to the same sections, which left repeats, long
sentences, broken wrapping and examples pinned to an old release.

## What Changes

- `README.md`: layout names the guides; Adoption step 5 and "Now and then" no longer repeat
  other sections; the plugin paragraph is split and rewrapped; Upgrading's first item and the
  Workflow table's owner review and merge rows are shorter.
- `docs/migrating.md`: shorter opening note, notes paragraph, `workflow` row and Superpowers
  paragraph; wrapping fixed.
- `adapters/claude/README.md`: examples use `<tag>` instead of `v0.1.0`; the two snippets are a
  list; the Superpowers pin and install text is split into short parts; the Superpowers table
  maps the owner review to `finishing-a-development-branch`.
- `instructions/core.md`, `workflow.md`, `superpowers.md`: rewrapped and shortened, no rule
  changed; the review rule no longer says "only then merge", which the owner review now governs.
- `roles/security-reviewer.md`: wrapping fixed. `adapters/codex/README.md`: a stale reference to
  `add-mcp` removed.
- Changelog line and roadmap row.

Checked and left as they are: the pilot prompt, the roadmap, the template, the other role briefs,
the MCP notes, the other adapter notes, the C4 docs. ADRs and released changelog sections are
history and are not rewritten.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: wording only, every requirement and test stays as it is.

## Impact

Docs and distributed text only. No code or test change.
