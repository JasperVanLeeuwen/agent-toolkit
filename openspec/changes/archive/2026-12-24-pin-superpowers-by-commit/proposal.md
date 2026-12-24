# Proposal

## Why

The settings snippet pins Superpowers to the tag `v7.1.0` in `obra/superpowers`. A tag is a
pointer its owner can move, so the toolkit doesn't control what that pin loads. Claude Code's
marketplace `ref` accepts a full commit SHA from v2.1.324 onward (marketplace reference, read
2026-12-24), which pins the exact content. The toolkit's own marketplace stays on its release
tag, because this repository never moves a pushed tag.

## What Changes

- `generate` requires each `recommended-plugins` entry's `ref` to be a full 40-character
  lowercase commit SHA, and exits 2 otherwise.
- `pyproject.toml` pins Superpowers to `522986dabe61efd8bee711a6ffe30df679cf6195`, the commit
  `v7.1.0` points at. A comment names the tag. `adapters/claude/settings.json` is regenerated.
- The Claude notes say the snippet needs Claude Code v2.1.324 or later, name the tag and the
  commit, and explain how to move the pin.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `claude-plugin`: a recommended plugin's `ref` must be a full commit SHA, and the scenarios use
  one.
- `adapter-notes`: the Claude notes state the minimum Claude Code version for the snippet.

## Impact

- `agent_toolkit/generate.py`, `pyproject.toml`, the generated `adapters/claude/settings.json`,
  `adapters/claude/README.md`, `tests/test_generate.py`, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers who paste the snippet need Claude Code v2.1.324 or later on every machine. Older
  versions can't load a marketplace pinned to a SHA.
