# Spec Delta

## ADDED Requirements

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
