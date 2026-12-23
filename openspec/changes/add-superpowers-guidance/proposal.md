# Proposal

## Why

The toolkit's workflow rules (plan, worktree, failing test first, evidence, review) are prose,
and agents skip steps. Superpowers (https://github.com/obra/superpowers, MIT) has skills that
carry out each of those steps, and it runs in most of the tools the toolkit supports, but today
the toolkit only mentions it as an optional extra in the Claude notes. Consumers should be
steered to it, without anything that blocks an agent, and its defaults (its own design and plan
files) must fit OpenSpec instead of competing with it.

## What Changes

- New opt-in instruction fragment `instructions/superpowers.md`. It tells agents which Superpowers
  skill to use at each workflow step and how those skills fit the repository's rules:
  - where the repository uses OpenSpec, brainstorming's design goes into the change's
    `proposal.md`, specs and `design.md`, not into Superpowers' own design file; the plan is the
    change's `tasks.md`, not a separate plan file; finishing a branch means review, then archive;
  - worktrees go where the Git rules say;
  - where the repository's rules and a skill's defaults differ, the repository's rules win;
  - when the skills are not available, agents follow the rules as written and do not stop or ask
    to install anything.
- `templates/consumer/toolkit.json` selects the new fragment.
- `generate`: an optional `recommended-plugins` list in `[tool.agent-toolkit.claude]` adds
  `enabledPlugins` entries to `adapters/claude/settings.json`. The toolkit sets it to
  `superpowers@claude-plugins-official`. Only plugins from Claude's official marketplace are
  accepted, because only that marketplace needs no `extraKnownMarketplaces` entry.
- Adapter notes: the Claude notes describe Superpowers as recommended (still not a dependency),
  explain the new fragment and the snippet entry, and say that each person still installs the
  plugin once. The Codex, Cursor, Copilot and Gemini notes say Superpowers exists for that tool
  and point at its README for installation.
- Not in this change: hooks or anything else that blocks; vendoring Superpowers skills; declaring
  Superpowers as a dependency of the `team-workflow` plugin.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `seed-content`: adds the `superpowers` fragment and its rules; the tool-neutral rule allows that
  one fragment to name Superpowers and its skills (still no agent product names).
- `claude-plugin`: the settings snippet can enable recommended plugins from the official
  marketplace, configured in `pyproject.toml`.
- `adapter-notes`: Superpowers becomes recommended in the Claude notes; stub notes say where
  Superpowers is available for their tool.

## Impact

- New `instructions/superpowers.md`; `templates/consumer/toolkit.json` gains `superpowers`.
- `agent_toolkit/generate.py` reads `recommended-plugins`; `pyproject.toml` sets it; the generated
  `adapters/claude/settings.json` gains one `enabledPlugins` entry.
- Tests: `tests/test_seed_content.py`, `tests/test_generate.py`.
- Docs: `adapters/claude/README.md`, the four stub READMEs, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers: opt-in. Existing manifests are unchanged until they select `superpowers`.
- `install`, `check` and `validate` need no code change.
