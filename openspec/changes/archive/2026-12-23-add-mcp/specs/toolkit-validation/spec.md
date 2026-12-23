## ADDED Requirements

### Requirement: MCP definitions name variables, never values
When `mcp/servers.json` exists, `validate` SHALL report an error for each rule of the
`mcp-servers` format it breaks, and for any string in it that looks like a secret: a known token
prefix (such as `ghp_`, `github_pat_`, `sk-`, `xoxb-`, `AKIA`) or a private-key header.

#### Scenario: Token in an argument
- **WHEN** an argument is `--token=ghp_abc123def456`
- **THEN** `validate` reports an error naming the server and saying to use an environment variable

#### Scenario: Manifest template selects a missing server
- **WHEN** the manifest template selects an MCP server that `mcp/servers.json` does not define
- **THEN** `validate` reports an error naming the template and the server
