# Spec Delta

## ADDED Requirements

### Requirement: Claude snippet version floor
`adapters/claude/README.md` SHALL say that the settings snippet pins recommended plugins to a
commit SHA, and that this needs Claude Code v2.1.324 or later on every machine that loads it. It
SHALL name the release tag that each pinned commit comes from, and say how to move the pin.

#### Scenario: Older Claude Code
- **WHEN** a maintainer reads the Superpowers section of the Claude notes
- **THEN** they learn that the pin is commit `522986dabe61efd8bee711a6ffe30df679cf6195` (tag
  `v7.1.0`), and that Claude Code before v2.1.324 can't load a marketplace pinned this way
