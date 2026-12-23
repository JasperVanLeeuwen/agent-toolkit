# Proposal

## Why

Consumer repos today carry hand-made copies of skills and instructions that drift apart and
that other agents never see. The toolkit needs the two commands that replace those copies:
`install`, which writes generated copies from a pinned toolkit ref, and `check`, which fails CI
and git hooks when a generated copy no longer matches what that ref produces.

## What Changes

- Consumer manifest `.agents/toolkit.json` (source, ref, instructions, skills, roles, mcp,
  targets) and lock `.agents/toolkit.lock.json` (resolved commit, selections, SHA-256 of every
  generated file and of the managed `AGENTS.md` block).
- Pinned source: the ref is fetched with git into a per-user cache, never into the consumer's
  working tree; tags and commit IDs are reused offline once cached. When the cached ref carries
  its own launcher, the command hands over to it, so the pinned version's code does the work.
- `install`:
  - copies selected skills and roles into each target (`agents`: `.agents/skills/`, `.agents/roles/`;
    `claude`: `.claude/skills/`, `.claude/agents/`), each file marked as generated;
  - writes the selected instruction fragments between markers in `AGENTS.md`, creating it from the
    toolkit's template when missing, and leaves everything outside the markers alone;
  - with the `claude` target, makes `CLAUDE.md` import `AGENTS.md`; existing `CLAUDE.md` content
    is never deleted (`--migrate-claude-md` or `--keep-claude-md` decides what happens to it);
  - removes files it generated earlier that are no longer selected, and only those;
  - never writes, overwrites or removes OpenSpec skills or files it did not generate; refuses to
    overwrite unmanaged copies unless `--adopt <name>` is given (the diff is shown first);
  - is idempotent; `--dry-run` shows the changes without making them.
- `check`: fails (exit 1) when the manifest and lock disagree, a selected item is missing, or a
  generated file differs from what the locked commit produces; prints the fix. Ignores everything
  not in the lock, OpenSpec skills included.
- Not in this change: MCP server installation (the manifest's `mcp` list must stay empty until
  the Claude adapter change), `init` and `upgrade` (release-preparation change).

## Capabilities

### New Capabilities
- `consumer-manifest`: the manifest and lock files: fields, validation and what the lock records.
- `toolkit-source`: fetching and caching a pinned toolkit ref with git, and handing over to it.
- `consumer-install`: what `install` writes, where, with which markers, and what it never touches.
- `drift-check`: what `check` compares, what it ignores, and how it reports.

### Modified Capabilities

## Impact

- New modules in `agent_toolkit/`: `manifest.py`, `source.py`, `plan.py`, `install.py`,
  `check.py`, `textfiles.py`, `openspec.py`; `cli.py` registers `install` and `check`.
- Tests build temporary git repos as toolkit sources and temporary consumer repos, including one
  with OpenSpec skills in both `.claude/skills/` and `.agents/skills/` and `.openspec-target`.
- Claude Code paths were checked against https://code.claude.com/docs/en/skills,
  https://code.claude.com/docs/en/sub-agents and https://code.claude.com/docs/en/memory on
  2026-12-23.
