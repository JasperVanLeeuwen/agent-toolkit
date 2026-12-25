# Spec Delta

## ADDED Requirements

### Requirement: Docs cover optional items
The README's Adoption and Upgrading sections SHALL say that `install` and `upgrade` ask about items the manifest
does not select and the repository does not have, that without a terminal they are listed instead, and that `--add` selects one. The walkthrough
SHALL say that an agent that upgrades asks the person which listed items to add.

#### Scenario: Reader upgrades
- **WHEN** a reader follows the Upgrading section
- **THEN** they learn that they will be asked about new items, and how to add one later

## MODIFIED Requirements

### Requirement: Upgrading lists what is left to do
The README's Upgrading section SHALL list what `upgrade` does not do:
- select a newly shipped fragment, skill, role or MCP server that the user did not choose;
- copy a changed hook template again;
- paste changed Claude snippets again;
- keep repository notes pointing at `.agents/toolkit.lock.json` instead of listing generated
  files.

#### Scenario: Upgrade adds a role
- **WHEN** a release ships a new opt-in role and a consumer runs `upgrade` without choosing it
- **THEN** the README has told them to add it later with `install --add`, and not to list the
  generated files in their own notes
