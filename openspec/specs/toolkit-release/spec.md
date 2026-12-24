# toolkit-release Specification

## Purpose

Fixes how a toolkit release is made: what is tested on which platforms, how the version, the
changelog and the generated files agree, and how the release tag is created and kept.

## Requirements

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

### Requirement: Tag only after a recorded local run
A release tag `vX.Y.Z` SHALL be created only on a `main` commit where `python -m unittest` and
`python agent-toolkit.py validate --strict` have passed locally on every operating system and
Python version available, which SHALL include Python 3.11. Once pushed, a tag SHALL never be
moved or deleted. A broken release is fixed by a new patch release.

#### Scenario: A run fails on one system
- **WHEN** the suite fails on Linux with Python 3.11 for the commit meant for `v0.2.0`
- **THEN** no `v0.2.0` tag is created until a fix on `main` passes everywhere

#### Scenario: Mistake found after tagging
- **WHEN** a problem is found in a pushed release tag
- **THEN** the fix ships as the next patch version, and the existing tag stays where it is

### Requirement: Changelog records where a release was tested
Each `## vX.Y.Z` section of `CHANGELOG.md` SHALL have a `Tested:` line. It names the operating
systems and Python versions the suite passed on for that release, and the ones it was not run on.

#### Scenario: Release section without a test record
- **WHEN** the changelog section for the `pyproject.toml` version has no `Tested:` line
- **THEN** the test suite fails

### Requirement: This repository takes each release after its tag
After a release tag `vX.Y.Z` is pushed, a following change SHALL run `upgrade vX.Y.Z` in this
repository, commit the manifest, the lock and the generated files, and show that `check` passes.
The release commit itself SHALL keep the previous pin, because its tag does not exist yet when it
is tested. `AGENTS.md` SHALL list this step under "Releases".

#### Scenario: v0.6.0 is tagged
- **WHEN** `v0.6.0` is pushed while this repository pins `v0.5.1`
- **THEN** the next change upgrades this repository to `v0.6.0` and `check` passes on it

#### Scenario: Release commit is tested
- **WHEN** the commit meant for `v0.6.0` is tested before tagging
- **THEN** its manifest still pins `v0.5.1`, and `check` passes against `v0.5.1`
