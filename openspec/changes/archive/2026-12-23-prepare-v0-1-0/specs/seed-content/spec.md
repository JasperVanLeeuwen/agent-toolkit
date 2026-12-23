# Spec Delta

## ADDED Requirements

### Requirement: Consumer CI template
The toolkit SHALL ship `templates/consumer/ci/agent-toolkit.yml`, a GitHub Actions workflow for
consumer repos. On each push and pull request it reads the source and ref from
`.agents/toolkit.json`, fetches that ref with git, and runs that toolkit's `check`. It SHALL
install no packages. It SHALL work for a tag, a branch or a full commit SHA as the ref.

#### Scenario: Drift fails the consumer's CI
- **WHEN** a consumer has copied the template to `.github/workflows/` and a pull request edits a
  generated skill file
- **THEN** the workflow's `check` step fails with exit code 1

#### Scenario: No package install
- **WHEN** the template is read
- **THEN** no step runs `pip`, `pipx`, `uv` or another package installer
