# Spec Delta

## ADDED Requirements

### Requirement: Guide covers starting OpenSpec in an existing project
`docs/migrating.md` SHALL end with a section "Starting OpenSpec in an existing project" that tells
the reader to start with empty specs, says where each kind of existing content goes, how to choose
and backfill the few areas worth it, and when a full conversion makes sense.

#### Scenario: Deciding what to do with existing documentation
- **WHEN** a reader has behaviour rules, decisions, guides and outdated plans in their documents
- **THEN** the section names one place for each, and says outdated plans are not converted

#### Scenario: Choosing what to backfill
- **WHEN** a reader wants specs for existing behaviour before changing it
- **THEN** the section says which areas are worth it, to do one area per change, and to have
  someone who knows the area approve it

### Requirement: Adoption section is easy to find
The guide's opening and its "Leave OpenSpec alone" section SHALL link to "Starting OpenSpec in an
existing project", so that readers who already use the toolkit find it too.

#### Scenario: Repository already on the toolkit
- **WHEN** a reader whose repository already has `.agents/toolkit.json` opens the guide to adopt
  OpenSpec
- **THEN** the opening links them to that section
