# Spec Delta

## ADDED Requirements

### Requirement: Upgrading lists what is left to do
The README's Upgrading section SHALL list what `upgrade` does not do:
- add newly shipped opt-in fragments, skills or roles to the manifest;
- copy a changed hook template again;
- paste changed Claude snippets again;
- keep repository notes pointing at `.agents/toolkit.lock.json` instead of listing generated
  files.

#### Scenario: Upgrade adds a role
- **WHEN** a release ships a new opt-in role and a consumer runs `upgrade`
- **THEN** the README has told them to add it to `roles` and run `install`, and not to list the
  generated files in their own notes
