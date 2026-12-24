# Spec Delta

## MODIFIED Requirements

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
