# Spec Delta

## ADDED Requirements

### Requirement: Adding a skill covers what it needs
The README's "Adding a skill" section SHALL say that a skill which needs something the toolkit does not
install names it in the `compatibility` field, in at most 500 characters, and that `install` and `upgrade`
show that text to consumers.

#### Scenario: Skill that needs a program
- **WHEN** a contributor adds a skill that needs a scanner
- **THEN** the "Adding a skill" section has told them to name it in `compatibility`

### Requirement: Docs say when no MCP servers ship
While `mcp/servers.json` defines no servers, the README's Adoption section, the MCP servers section of
`docs/migrating.md` and `mcp/README.md` SHALL say that the toolkit ships none yet. Once it defines one, they
SHALL NOT say so.

#### Scenario: Reader looks for a server to select
- **WHEN** `mcp/servers.json` has an empty `servers` object and a reader follows the Adoption section
- **THEN** they learn that there is no server to list under `mcp` yet

#### Scenario: First server is added
- **WHEN** a change adds a server to `mcp/servers.json` and leaves the docs as they are
- **THEN** the test suite fails
