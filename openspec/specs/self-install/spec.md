# self-install Specification

## Purpose

Makes this repository a consumer of its own released toolkit, so contributors work with the setup
consumers get and every release is used here before consumers take it.

## Requirements

### Requirement: The manifest pins a released tag of this toolkit
This repository SHALL have `.agents/toolkit.json`. Its `source` SHALL be the toolkit repository
named in the consumer manifest template, and its `ref` SHALL be a release tag `vX.Y.Z` that has a
`## vX.Y.Z` section in `CHANGELOG.md`. The test suite SHALL check this without network access.

#### Scenario: Manifest pins a release
- **WHEN** `.agents/toolkit.json` has `ref` `v0.5.1` and `CHANGELOG.md` has a `## v0.5.1` section
- **THEN** the test passes

#### Scenario: Manifest pins a branch
- **WHEN** `.agents/toolkit.json` has `ref` `main`
- **THEN** the test suite fails

#### Scenario: Manifest pins an unreleased version
- **WHEN** `.agents/toolkit.json` has `ref` `v9.9.9` and `CHANGELOG.md` has no `## v9.9.9` section
- **THEN** the test suite fails

### Requirement: The installed files match the pinned release
On `main`, `python agent-toolkit.py check` SHALL pass in this repository. `AGENTS.md` SHALL tell
contributors to run it, with `python -m unittest` and `validate`, before saying work is done.

#### Scenario: A generated file is edited by hand
- **WHEN** a contributor edits `.claude/agents/reviewer.md` in this repository
- **THEN** `check` fails and names the file, and the fix is made in `roles/reviewer.md` and
  released

### Requirement: Distributed rules reach AGENTS.md only through the managed block
This repository's `AGENTS.md` SHALL hold, outside the managed block, only facts about developing
this repository. It SHALL NOT copy rules that an installed fragment already states. It SHALL say
that distributed content arrives only through the managed block that `install` writes.

#### Scenario: A general rule changes
- **WHEN** the `testing` fragment changes and this repository upgrades to the release that ships it
- **THEN** the new rule reaches this repository's `AGENTS.md` through the managed block, and there
  is no hand-kept copy of the old rule to update

### Requirement: Tests tell OpenSpec skills from installed skills
Tests that check this repository's own OpenSpec skills SHALL read only skill folders named
`openspec*` under `.agents/skills/` and `.claude/skills/`. Skills installed by the toolkit in the
same folders SHALL NOT make them fail.

#### Scenario: c4-architecture is installed
- **WHEN** `install` has written `.claude/skills/c4-architecture/SKILL.md`
- **THEN** the OpenSpec frontmatter test checks only the `openspec*` folders and passes

### Requirement: The project settings turn the toolkit's plugin off
This repository's `.claude/settings.json` SHALL set the toolkit's own Claude plugin
(`<plugin>@<marketplace>` from `.claude-plugin/marketplace.json`) to `false` under
`enabledPlugins`, so its skills and role agents do not load next to the installed copies.
`AGENTS.md` SHALL say why. The test suite SHALL check the setting.

#### Scenario: Contributor with the plugin enabled for their user
- **WHEN** a contributor who enabled `team-workflow` in their user settings opens this repository
  or one of its worktrees
- **THEN** the committed project setting keeps the plugin off, and each skill and role agent loads
  once

#### Scenario: Setting removed
- **WHEN** `.claude/settings.json` no longer sets `team-workflow@agent-toolkit` to `false`
- **THEN** the test suite fails
