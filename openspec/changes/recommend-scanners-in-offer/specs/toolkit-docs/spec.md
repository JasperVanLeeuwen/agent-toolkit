# Spec Delta

## MODIFIED Requirements

### Requirement: Docs cover the security scan
`README.md` and `docs/using-the-toolkit.md` SHALL say what the `security-scan` skill does, that it is not
selected by default, how to turn it on, and that the toolkit does not install scanners. Both SHALL name and link
the scanners the skill recommends, and say what each is useful for.

#### Scenario: Turning it on
- **WHEN** a consumer reads the README
- **THEN** they find that they add `security-scan` to `skills`, run `install`, and install the scanners themselves

#### Scenario: Which scanners
- **WHEN** a consumer without dependency files reads the README
- **THEN** they find that Betterleaks is useful for them too, and that OSV-Scanner is for repositories with
  dependency files
