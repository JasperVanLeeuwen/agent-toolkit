## ADDED Requirements

### Requirement: MCP entries match the locked commit
`check` SHALL fail when an MCP entry the lock records is missing from `.mcp.json`, differs from
what the locked commit produces, or when `.mcp.json` cannot be read. It SHALL ignore every other
server in the file.

#### Scenario: Edited entry
- **WHEN** an owned entry's `args` were changed by hand
- **THEN** `check` exits 1 naming the server and saying to move the change upstream

#### Scenario: Consumer server
- **WHEN** the consumer added its own server to `.mcp.json`
- **THEN** `check` still passes
