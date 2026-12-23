# Spec Delta

## ADDED Requirements

### Requirement: Manifest template pins the current release
When `templates/consumer/toolkit.json` exists, `validate` SHALL report an error unless its `ref`
is `v<project.version>`, using the version in `pyproject.toml`. A release then always ships a
template, and so an `init`, that pins that same release.

#### Scenario: Template pins an older release
- **WHEN** `pyproject.toml` says `0.2.0` and the manifest template has `"ref": "v0.1.0"`
- **THEN** `validate` reports an error naming the template, its ref and `v0.2.0`

#### Scenario: Template matches
- **WHEN** `pyproject.toml` says `0.1.0` and the manifest template has `"ref": "v0.1.0"`
- **THEN** `validate` reports no error for the template's ref
