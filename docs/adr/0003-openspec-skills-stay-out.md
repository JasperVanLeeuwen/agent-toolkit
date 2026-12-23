# 0003. OpenSpec skills stay out of the toolkit

## Status

Accepted, 2026-12-23. First released in v0.1.0.

## Context

Several consumers, and this repository, use OpenSpec. `openspec init` and `openspec update` write
their own skills into `.claude/skills/` and `.agents/skills/`. Those are the same folders the
toolkit installs into. OpenSpec also writes marker files such as
`.agents/skills/.openspec-target`.

These skills belong to the OpenSpec CLI: their content follows the installed CLI version, and
`openspec update` rewrites them. If the toolkit copied, checked or edited them, two tools would
own the same files, and each `openspec update` would show up as drift or be undone by `install`.

## Decision

The toolkit never owns, copies, edits, checks or deletes OpenSpec's skills or marker files:

- **`validate`** fails on any toolkit skill named `openspec*` or carrying
  `metadata.author: openspec`.
- **`install`**:
  - never writes, overwrites or removes an OpenSpec skill folder;
  - refuses a toolkit skill whose name would collide with one;
  - leaves `.openspec-target` and any other dotfile it did not create alone.
- **`check`** ignores OpenSpec skills. The lock lists only files the toolkit generated.
- **The `openspec` instruction fragment** tells agents to run `openspec update` to refresh those
  skills, and never to edit or copy them.
- **The tests** include an OpenSpec fixture that must stay byte-for-byte unchanged through
  `install` and `check`.

## Alternatives considered

- **Vendor the OpenSpec skills like any other skill.** This would give one install path for every
  skill. But the vendored copies would lag the CLI each consumer has installed, and
  `openspec update` would fight `install` over the same files.
- **Install them but exclude them from `check`.** This avoids the drift reports, but `install`
  would still overwrite what `openspec update` wrote, and nobody could tell which tool last
  changed the files.
- **Generate them by running `openspec update` from `install`.** This would make the toolkit
  depend on a Node.js tool, against ADR 0002, and on whichever OpenSpec version happens to be
  installed.

## Consequences

- OpenSpec and the toolkit share the skill folders without conflict. Each tool owns only its own
  entries.
- Consumers who use OpenSpec run `openspec update` themselves. The toolkit only tells them to.
- Toolkit skill names cannot start with `openspec`.
