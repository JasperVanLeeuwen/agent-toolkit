## ADDED Requirements

### Requirement: MCP servers are merged into .mcp.json
With the `claude` target, `install` SHALL write each selected MCP server's entry into the
`mcpServers` object of `.mcp.json` at the repository root, creating the file when it is missing.
It SHALL keep every other server and key, keep the file's line-ending style, and leave the file
untouched when nothing changes.

#### Scenario: Existing consumer servers
- **WHEN** `.mcp.json` already has a server `local-db` and the manifest selects `github`
- **THEN** after `install` the file has both servers, and `local-db` is unchanged

#### Scenario: Unparseable file
- **WHEN** `.mcp.json` is not valid JSON
- **THEN** `install` stops, changes nothing, and says to fix `.mcp.json` by hand

### Requirement: Only owned MCP entries are changed
`install` SHALL treat an `mcpServers` entry as its own only when the lock records it. It SHALL
refuse, changing nothing, to overwrite an entry with a selected name that it does not own and
that differs, unless `--adopt <name>` is given (the differences are shown first). An identical
entry SHALL be taken over silently.

#### Scenario: Name taken by the consumer
- **WHEN** `.mcp.json` has the consumer's own `github` entry, different from the toolkit's
- **THEN** `install` stops and suggests `install --adopt github`

### Requirement: Owned MCP entries are updated and removed safely
`install` SHALL update an owned entry whose hash still matches the lock, and remove an owned
entry that is no longer selected. It SHALL refuse to update or remove an owned entry edited by
hand. When the last entry goes and the file holds nothing else, the file SHALL be removed.

#### Scenario: Deselected server
- **WHEN** a server installed earlier is removed from the manifest
- **THEN** `install` removes its entry, keeps the consumer's servers, and drops it from the lock

#### Scenario: Hand-edited entry
- **WHEN** an owned entry was edited in `.mcp.json` and `install` would change or remove it
- **THEN** `install` stops, changes nothing, and names the server
