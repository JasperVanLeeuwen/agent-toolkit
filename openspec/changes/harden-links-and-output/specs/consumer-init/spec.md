# Spec Delta

## ADDED Requirements

### Requirement: init does not write through a link
`init` SHALL refuse, with exit code 2 and writing nothing, when the manifest's path in the repository is a link
or lies below a linked folder.

#### Scenario: Linked .agents
- **WHEN** `.agents` is a link to an empty folder elsewhere and a user runs `init`
- **THEN** the exit code is 2, the message names `.agents`, and the folder is still empty

#### Scenario: Manifest that links to nothing
- **WHEN** `.agents/toolkit.json` is a link to a file that does not exist and a user runs `init`
- **THEN** the exit code is 2, the message names the link, and that file still does not exist
