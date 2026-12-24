# Spec Delta

## ADDED Requirements

### Requirement: Source never looks like an option
The manifest's `source` SHALL NOT start with `-`. A manifest whose source does SHALL be a usage
error that names `source`, raised before any git command runs.

#### Scenario: Option-like source
- **WHEN** the manifest has `"source": "--upload-pack=touch x://host/repo"`
- **THEN** `install` exits 2 saying `source` must not start with `-`, and runs no git command
