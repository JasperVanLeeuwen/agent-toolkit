## ADDED Requirements

### Requirement: Selected items and MCP servers exist in the pinned toolkit
Every selected instruction, skill, role and MCP server SHALL exist in the toolkit at the pinned
ref; the `core` instruction fragment SHALL always be included, first, whether or not it is
listed. A selected skill whose name starts with `openspec` SHALL be refused. Selecting any MCP
server SHALL require the `claude` target.

#### Scenario: Unknown skill
- **WHEN** the manifest selects skill `nope` and the toolkit has no `skills/nope/`
- **THEN** `install` exits 2 saying the toolkit at that ref has no skill `nope`

#### Scenario: OpenSpec skill selected
- **WHEN** the manifest selects skill `openspec-propose`
- **THEN** `install` exits 2 saying OpenSpec skills come from `openspec update`, not the toolkit

#### Scenario: Unknown MCP server
- **WHEN** the manifest selects MCP server `nope` and the toolkit's `mcp/servers.json` has no `nope`
- **THEN** `install` exits 2 saying the toolkit at that ref has no MCP server `nope`

#### Scenario: MCP without the claude target
- **WHEN** the manifest selects an MCP server and its targets are only `agents`
- **THEN** `install` exits 2 saying MCP servers are written to `.mcp.json` for the `claude` target

## MODIFIED Requirements

### Requirement: Lock contents
`install` SHALL write `.agents/toolkit.lock.json` with the source, ref, resolved commit, the
effective selections, the SHA-256 of every file it generated (keyed by repo-relative `/` path),
of the managed `AGENTS.md` block, and, when it owns any, of each MCP entry it wrote to `.mcp.json`
(keyed by server name). It SHALL list no other files or servers, and SHALL be written with sorted
keys so that an unchanged install leaves it byte-for-byte unchanged.

#### Scenario: Lock lists only generated files
- **WHEN** a consumer repo with OpenSpec skills runs `install`
- **THEN** no path under an OpenSpec skill folder, and no `.openspec-target` file, appears in the lock

#### Scenario: Line endings do not change hashes
- **WHEN** a generated text file is checked out with CRLF line endings
- **THEN** its hash equals the hash of the same file with LF line endings

#### Scenario: No MCP servers
- **WHEN** the manifest selects no MCP servers
- **THEN** the lock has no `mcpServers` key

#### Scenario: Consumer servers are not locked
- **WHEN** `.mcp.json` also holds a server the consumer added
- **THEN** that server's name does not appear in the lock

## REMOVED Requirements

### Requirement: Selected items must exist in the pinned toolkit
**Reason**: Its "MCP not yet supported" scenario no longer holds: MCP servers can now be selected.
**Migration**: Replaced by "Selected items and MCP servers exist in the pinned toolkit", which keeps
every other rule and adds the MCP ones.
