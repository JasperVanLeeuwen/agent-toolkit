# Spec Delta

## ADDED Requirements

### Requirement: Adoption covers init, install and check
The README's Adoption section SHALL give the commands to:
- fetch the pinned toolkit ref;
- run `init` and `install`;
- run `check` before merging.

It SHALL NOT tell the reader to add a CI workflow file. It SHALL also give the Claude plugin
install commands, which name the generated marketplace and plugin.

#### Scenario: Claude plugin line
- **WHEN** the Adoption section is read
- **THEN** it holds `/plugin marketplace add` with the repository, and `/plugin install` with
  `<plugin>@<marketplace>` as `pyproject.toml` names them

#### Scenario: No workflow file
- **WHEN** the Adoption section is read
- **THEN** it names `check` and does not mention `templates/consumer/ci` or `.github/workflows`

## REMOVED Requirements

### Requirement: Adoption covers init, install and CI
**Reason**: The consumer CI template is removed (see `seed-content`).
**Migration**: Replaced by "Adoption covers init, install and check".
