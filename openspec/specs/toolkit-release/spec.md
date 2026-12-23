# toolkit-release Specification

## Purpose

Fixes how a toolkit release is made: what is tested on which platforms, how the version, the
changelog and the generated files agree, and how the release tag is created and kept.

## Requirements

### Requirement: CI on every platform with no install step
The repository SHALL have a CI workflow that runs `python -m unittest` and
`python agent-toolkit.py validate --strict` on every push and pull request. It SHALL run on
Windows, macOS and Linux, each with Python 3.11 and the latest stable Python. Its only steps are
the repository checkout, the Python setup and those two commands: no package install step.

#### Scenario: Workflow matrix
- **WHEN** the CI workflow file is read
- **THEN** its matrix covers the three operating systems, and Python 3.11 and the latest version
- **AND** no step runs `pip`, `pipx`, `uv` or another package installer

### Requirement: Version, changelog and generated files agree
For a release `X.Y.Z`:
- `pyproject.toml` SHALL have version `X.Y.Z`;
- `CHANGELOG.md` SHALL have a `## vX.Y.Z` section listing the release's changes and its
  migration notes;
- the generated Claude files SHALL be current for that version (`validate --strict` passes).

#### Scenario: Release commit
- **WHEN** the commit to be tagged `v0.1.0` is checked
- **THEN** `pyproject.toml` says `0.1.0`, `CHANGELOG.md` has a `## v0.1.0` section
- **AND** `validate --strict` passes

### Requirement: Tag only a commit that passed CI
A release tag `vX.Y.Z` SHALL be created only on a `main` commit whose CI run passed on every
platform. Once pushed, it SHALL never be moved or deleted. A broken release is fixed by a new
patch release.

#### Scenario: CI fails after the push
- **WHEN** CI fails on the `main` commit meant for `v0.1.0`
- **THEN** no `v0.1.0` tag is created until a fix on `main` passes CI

#### Scenario: Mistake found after tagging
- **WHEN** a problem is found in a pushed release tag
- **THEN** the fix ships as the next patch version, and the existing tag stays where it is
