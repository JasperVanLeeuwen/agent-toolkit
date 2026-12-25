# Spec Delta

## ADDED Requirements

### Requirement: Docs cover the security scan
`README.md` and `docs/using-the-toolkit.md` SHALL say what the `security-scan` skill does, that it is not
selected by default, how to turn it on, and that the toolkit does not install scanners.

#### Scenario: Turning it on
- **WHEN** a consumer reads the README
- **THEN** they find that they add `security-scan` to `skills`, run `install`, and install the scanners themselves
