# Spec Delta

## ADDED Requirements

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
