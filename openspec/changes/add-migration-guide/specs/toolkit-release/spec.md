# Spec Delta

## ADDED Requirements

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

## REMOVED Requirements

### Requirement: CI on every platform with no install step
**Reason**: The repository has no CI service, and the workflow file never ran. The owner chose to
remove it rather than keep a workflow that does not run.
**Migration**: Releases are tested by a local run on every available system, recorded in the
changelog (see "Tag only after a recorded local run" and "Changelog records where a release was
tested"). The consumer CI template in `templates/consumer/ci/` is not affected.

### Requirement: Tag only a commit that passed CI
**Reason**: Without CI it could not be met, and `v0.1.0` was tagged after a local run instead.
**Migration**: Replaced by "Tag only after a recorded local run", which keeps the never-move rule.
