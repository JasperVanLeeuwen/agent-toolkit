## MODIFIED Requirements

### Requirement: Settings snippet
`generate` SHALL write `adapters/claude/settings.json`: an `extraKnownMarketplaces` entry for the
marketplace with a `github` source naming the repository and `ref` set to `v<version>`, and an
`enabledPlugins` object with `<plugin>@<marketplace>` set to `true` first, followed by each
recommended plugin, in the order listed, set to `true`.

#### Scenario: Pinned to the release tag
- **WHEN** the project version is `0.1.0`
- **THEN** the snippet's marketplace source has `"ref": "v0.1.0"`

#### Scenario: Recommended plugin enabled
- **WHEN** `recommended-plugins` is `["superpowers@claude-plugins-official"]`
- **THEN** `enabledPlugins` holds the toolkit's plugin and then
  `"superpowers@claude-plugins-official": true`, and `extraKnownMarketplaces` holds only the
  toolkit's marketplace

#### Scenario: No recommended plugins
- **WHEN** `recommended-plugins` is missing or empty
- **THEN** `enabledPlugins` holds only the toolkit's plugin

## ADDED Requirements

### Requirement: Recommended plugins
`generate` SHALL read the optional key `recommended-plugins` from `[tool.agent-toolkit.claude]`: a
list of `<plugin>@claude-plugins-official` strings, where `<plugin>` is lowercase letters, digits
and single hyphens. It SHALL exit 2, writing nothing, when the key is not such a list.

#### Scenario: Recommended plugin from another marketplace
- **WHEN** `recommended-plugins` holds `superpowers@superpowers-marketplace`
- **THEN** it exits 2 saying only plugins from `claude-plugins-official` can be recommended,
  because only that marketplace needs no `extraKnownMarketplaces` entry

#### Scenario: Recommended plugin malformed
- **WHEN** `recommended-plugins` is a string, or holds `Superpowers` or `superpowers@`
- **THEN** it exits 2 naming the key and the expected `<plugin>@claude-plugins-official` form
