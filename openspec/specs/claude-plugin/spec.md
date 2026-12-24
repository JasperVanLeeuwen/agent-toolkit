# claude-plugin Specification

## Purpose

The toolkit repository is also a Claude Code plugin marketplace, so Claude users can enable the
toolkit's skills and role briefs in any repository, pinned to a release tag, without copies. The
manifests and the settings snippet are generated, never written by hand.

## Requirements

### Requirement: Plugin settings in pyproject.toml
`generate` SHALL read the string keys `marketplace`, `plugin`, `owner` and `repository`
(`owner/name` on GitHub) from `[tool.agent-toolkit.claude]` in `pyproject.toml`. It SHALL exit 2,
writing nothing, when a key is missing, when `marketplace` or `plugin` is not lowercase letters,
digits and single hyphens, or when `marketplace` is a name Claude Code reserves.

#### Scenario: Table missing
- **WHEN** `generate` runs in a toolkit whose `pyproject.toml` has no `[tool.agent-toolkit.claude]`
- **THEN** it exits 2 naming the table and the keys it needs

#### Scenario: Reserved marketplace name
- **WHEN** `marketplace` is `claude-plugins-official`, `claude-code-plugins`,
  `anthropic-marketplace`, or starts with `claudeai-`
- **THEN** it exits 2 saying the name is reserved by Claude Code

### Requirement: Marketplace manifest
`generate` SHALL write `.claude-plugin/marketplace.json` with the marketplace `name`, an `owner`
object with `name`, the project description, and one plugin entry whose `name` is the plugin
name, whose `source` is `"./"` (the repository root) and whose `description` is the project
description.

#### Scenario: One plugin at the root
- **WHEN** `generate` runs
- **THEN** `marketplace.json` lists exactly one plugin, with source `./`

### Requirement: Plugin manifest
`generate` SHALL write `.claude-plugin/plugin.json` with the plugin `name`, the project `version`
and `description`, an `author` object naming the owner, `license` from the project, and an `agents` list holding `./roles/<name>.md`
for every role brief in name order, left out when there are none. Skills SHALL come from the
plugin's default `skills/` scan, so `plugin.json` names no skills.

#### Scenario: Roles become agents
- **WHEN** `roles/` holds `reviewer.md` and `architect.md`
- **THEN** `plugin.json` lists `./roles/architect.md` and `./roles/reviewer.md` under `agents`

#### Scenario: No roles
- **WHEN** `roles/` is empty or missing
- **THEN** `plugin.json` has no `agents` key

### Requirement: Settings snippet
`generate` SHALL write `adapters/claude/settings.json`: an `extraKnownMarketplaces` entry for the
marketplace with a `github` source naming the repository and `ref` set to `v<version>`, followed by
one entry per recommended plugin's marketplace with a `github` source naming its repository and
ref; and an `enabledPlugins` object with `<plugin>@<marketplace>` set to `true` first, followed by
each recommended plugin, in the order listed, set to `true`.

#### Scenario: Pinned to the release tag
- **WHEN** the project version is `0.1.0`
- **THEN** the snippet's marketplace source has `"ref": "v0.1.0"`

#### Scenario: Recommended plugin enabled
- **WHEN** `recommended-plugins` holds plugin `superpowers`, marketplace `superpowers-dev`,
  repository `obra/superpowers` and ref `522986dabe61efd8bee711a6ffe30df679cf6195`
- **THEN** `extraKnownMarketplaces` holds the toolkit's marketplace and then `superpowers-dev`
  with `{"source": "github", "repo": "obra/superpowers", "ref": "522986dabe61efd8bee711a6ffe30df679cf6195"}`,
  and `enabledPlugins` holds the toolkit's plugin and then `"superpowers@superpowers-dev": true`

#### Scenario: No recommended plugins
- **WHEN** `recommended-plugins` is missing or empty
- **THEN** the snippet holds only the toolkit's marketplace and plugin

### Requirement: Stable output
Every generated file SHALL be UTF-8 JSON with two-space indentation, LF line endings and a final
newline, with keys in a fixed order, so running `generate` twice changes nothing. `generate`
SHALL print each file it created or updated and say when nothing changed.

#### Scenario: Second run
- **WHEN** `generate` runs twice
- **THEN** the second run reports that nothing changed and the files are byte-for-byte the same

### Requirement: Recommended plugins
`generate` SHALL read the optional `recommended-plugins` from `[tool.agent-toolkit.claude]`: an
array of tables, each with the string keys `plugin`, `marketplace`, `repository` (`owner/name` on
GitHub) and `ref`, a full 40-character lowercase commit SHA. It SHALL exit 2, writing nothing,
when an entry breaks the rules in this requirement's scenarios.

#### Scenario: Key missing from an entry
- **WHEN** an entry has no `ref`, or `recommended-plugins` is not an array of tables
- **THEN** it exits 2 naming `recommended-plugins` and the keys each entry needs

#### Scenario: Ref is not a commit
- **WHEN** an entry's `ref` is a tag or branch such as `v7.1.0`, or an abbreviated or uppercase SHA
- **THEN** it exits 2 naming the entry and saying `ref` must be a full 40-character lowercase commit SHA

#### Scenario: Invalid names
- **WHEN** an entry's `plugin` or `marketplace` is not lowercase letters, digits and single
  hyphens, or its `repository` is not `owner/name`
- **THEN** it exits 2 naming the entry and the key

#### Scenario: Marketplace clashes
- **WHEN** an entry's `marketplace` is a name Claude Code reserves, or is the toolkit's own
  marketplace, or two entries name the same marketplace with different repositories or refs
- **THEN** it exits 2 naming the marketplace and the clash

#### Scenario: Same plugin twice
- **WHEN** two entries name the same `plugin` and `marketplace`
- **THEN** it exits 2 naming the duplicate

### Requirement: Recommended-only snippet
When `recommended-plugins` has entries, `generate` SHALL also write
`adapters/claude/settings-recommended.json`. It SHALL hold an `extraKnownMarketplaces` entry per
recommended plugin's marketplace and an `enabledPlugins` entry per recommended plugin, with the
same pins and in the same order as `settings.json`. It SHALL NOT name the toolkit's own
marketplace or plugin. Without recommended plugins, `generate` SHALL NOT write it.

#### Scenario: Consumer that installs copies
- **WHEN** `recommended-plugins` holds Superpowers
- **THEN** `settings-recommended.json` holds only the `superpowers-dev` marketplace and
  `"superpowers@superpowers-dev": true`, and no `agent-toolkit` or `team-workflow` entry

#### Scenario: Nothing recommended
- **WHEN** `recommended-plugins` is missing or empty
- **THEN** `generate` writes no `settings-recommended.json`
