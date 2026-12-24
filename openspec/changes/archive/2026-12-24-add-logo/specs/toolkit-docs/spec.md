## ADDED Requirements

### Requirement: README shows the logo
`README.md` SHALL show the logo above its `# agent-toolkit` title, using `docs/assets/logo-dark.svg` for
readers with a dark theme and `docs/assets/logo-light.svg` for everyone else, with alternative text. The
title SHALL stay.

#### Scenario: Dark theme
- **WHEN** a reader whose theme is dark opens the README
- **THEN** the logo comes from `docs/assets/logo-dark.svg`

#### Scenario: No theme support
- **WHEN** a viewer ignores the theme choice
- **THEN** the logo comes from `docs/assets/logo-light.svg`

### Requirement: Logo files stand on their own
`logo-light.svg`, `logo-dark.svg` and `icon.svg` in `docs/assets/` SHALL be valid SVG that needs no
installed font and loads nothing from elsewhere. The two logo files SHALL differ only in colour. The icon
SHALL be square.

#### Scenario: Font not installed
- **WHEN** the logo is shown on a machine without the Lexend font
- **THEN** the name looks the same, because its letters are shapes

#### Scenario: One logo file edited
- **WHEN** a shape changes in only one of the two logo files
- **THEN** the tests fail
