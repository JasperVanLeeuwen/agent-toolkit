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
marketplace with a `github` source naming the repository and `ref` set to `v<version>`, and an
`enabledPlugins` entry `<plugin>@<marketplace>` set to `true`.

#### Scenario: Pinned to the release tag
- **WHEN** the project version is `0.1.0`
- **THEN** the snippet's marketplace source has `"ref": "v0.1.0"`

### Requirement: Stable output
Every generated file SHALL be UTF-8 JSON with two-space indentation, LF line endings and a final
newline, with keys in a fixed order, so running `generate` twice changes nothing. `generate`
SHALL print each file it created or updated and say when nothing changed.

#### Scenario: Second run
- **WHEN** `generate` runs twice
- **THEN** the second run reports that nothing changed and the files are byte-for-byte the same
