# Proposal

## Why

This repository writes the toolkit but does not use it. The role briefs are only files to read
(`AGENTS.md` says "see `roles/reviewer.md`"), not agents a tool can start, and the working rules
in `AGENTS.md` are a hand-kept copy of what the `workflow`, `testing`, `git` and
`decisions-and-changelog` fragments say. The two copies can drift apart. Installing the toolkit
here gives contributors the same setup consumers get, and every release is tried in a real
consumer before anyone else takes it.

A trial install of `v0.5.1` into a clone of this repository passed `install`, `check` and
`validate`. One test failed: `tests/test_frontmatter.py` assumes every skill in `.claude/skills/`
and `.agents/skills/` is an OpenSpec skill, so the installed `c4-architecture` breaks it.

## What Changes

- `.agents/toolkit.json`, written by `init` with the template's default selection and pinned to
  `v0.5.1`. `install` adds the managed block to `AGENTS.md`, the `c4-architecture` skill and the
  three role briefs under `.agents/` and `.claude/`, and `.agents/toolkit.lock.json`.
- `tests/test_frontmatter.py`: the test of this repository's OpenSpec skills reads only folders
  named `openspec*`.
- A new test: this repository's manifest pins the toolkit's own repository and a released tag that
  has a section in `CHANGELOG.md`, never a branch.
- `AGENTS.md`, the part above the managed block:
  - the opening no longer says distributed content must stay out of this file; it says
    distributed content arrives only through the managed block, which `install` writes;
  - "How to work" keeps only what is particular to this repository (OpenSpec for every change,
    the worktree folder, offline fixture tests, the commands to run as evidence, the C4 rule,
    releases) and leaves the general rules to the managed block;
  - "Show the evidence" adds `check` to `python -m unittest` and `validate`;
  - "Releases" adds a last step: after the tag is pushed, upgrade this repository to it;
  - why `.claude/settings.json` keeps the `team-workflow` plugin off here;
  - the layout lists `.agents/toolkit.json` and the lock.
- `.claude/settings.json`: `"team-workflow@agent-toolkit": false` under `enabledPlugins`. With the
  plugin on, the skills and role agents load twice. The setting is committed, so it holds in every
  worktree, and a test checks it.
- `CHANGELOG.md`: an `## Unreleased` line. `docs/roadmap.md`: a Done row.

Out of scope: the pre-push hook. Running `check` is part of "Show the evidence", and the hook
asks each contributor to set `core.hooksPath` and `AGENT_TOOLKIT` in every clone. It can be added
later.

## Capabilities

### New Capabilities
- `self-install`: this repository is a consumer of its own released toolkit. Its manifest pins a
  release tag, `check` passes, and its `AGENTS.md` gets distributed rules only through the managed
  block. Its project settings turn the toolkit's own Claude plugin off.

### Modified Capabilities
- `toolkit-release`: after a release tag is pushed, this repository is upgraded to it.

## Impact

- New files: `.agents/toolkit.json`, `.agents/toolkit.lock.json`, `.agents/roles/`,
  `.claude/agents/`, `.agents/skills/c4-architecture/`, `.claude/skills/c4-architecture/` and
  `.claude/settings.json`. All but the manifest and the settings are generated. None is in the
  plugin root's forbidden list (the root `agents/` folder is forbidden, `.claude/agents/` is not),
  and `.claude/` is not a plugin component. There is no `.mcp.json`, because `mcp/servers.json`
  is empty.
- `AGENTS.md` grows by the managed block (about 160 lines) and loses most of "How to work".
  `tests/test_architecture.py` still finds `docs/architecture/` in "How to work" and in "Layout".
- No code in `agent_toolkit/` changes. Consumers have nothing to do.
- Contributors: `check` needs network access or a toolkit cache to fetch `v0.5.1`. The
  `team-workflow` plugin is off in this repository even for contributors who enabled it for their
  user.
