# Spec Delta

## ADDED Requirements

### Requirement: Docs cover optional items
The README's Adoption and Upgrading sections SHALL say that `install` and `upgrade` ask about items the manifest
does not select, that without a terminal they are listed instead, and that `--add` selects one. The walkthrough
SHALL say that an agent that upgrades asks the person which listed items to add.

#### Scenario: Reader upgrades
- **WHEN** a reader follows the Upgrading section
- **THEN** they learn that they will be asked about new items, and how to add one later
