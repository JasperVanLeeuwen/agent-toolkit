# mcp-servers Specification

## Purpose

The toolkit defines MCP servers once, in a tool-neutral file that names the environment
variables a server needs and never their values, so consumer repos can share server
configuration without sharing secrets.

## Requirements

### Requirement: Neutral definition file
`mcp/servers.json` SHALL be a JSON object with a `servers` object mapping each server name
(lowercase letters, digits and single hyphens) to a definition with a non-empty `description` and
exactly one of `command` (a stdio server) or `url` (an HTTP server). No other keys are allowed.

#### Scenario: Both command and url
- **WHEN** a definition has both `command` and `url`
- **THEN** the definition is invalid, and the error names the server

### Requirement: Stdio servers
A stdio definition SHALL have a non-empty string `command`, an optional `args` list of strings,
and an optional `env` object whose keys and values are environment variable names
(`[A-Z_][A-Z0-9_]*`). Each `env` value names the host variable that supplies that key.

#### Scenario: Variable passed through under another name
- **WHEN** `env` is `{"GITHUB_PERSONAL_ACCESS_TOKEN": "GITHUB_TOKEN"}`
- **THEN** the server receives `GITHUB_PERSONAL_ACCESS_TOKEN` with the value of the host's `GITHUB_TOKEN`

### Requirement: HTTP servers
An HTTP definition SHALL have a `url` starting with `https://`, or `http://localhost` or
`http://127.0.0.1`, and optional `headers` whose values are a single `${VAR}` reference, optionally
preceded by one word and a space (such as `Bearer ${API_TOKEN}`).

#### Scenario: Literal token in a header
- **WHEN** a header value is `Bearer abc123`
- **THEN** the definition is invalid, and the error says to reference an environment variable

### Requirement: Variable references
In `command`, `args` and `url`, a `$` SHALL only start a reference written `${VAR}` or
`${VAR:-default}`, because that is the form Claude Code expands.

#### Scenario: Unbraced reference
- **WHEN** an argument is `$HOME/data`
- **THEN** the definition is invalid, and the error suggests `${HOME}`

### Requirement: Rendering for .mcp.json
A stdio definition SHALL become `{"type": "stdio", "command", "args", "env"}`, with each `env`
value written as `${VAR}`. An HTTP definition SHALL become `{"type": "http", "url", "headers"}`.
Empty `args`, `env` and `headers` SHALL be left out, and `description` is never written.

#### Scenario: Stdio entry
- **WHEN** a stdio server has `env` `{"API_KEY": "SERVICE_KEY"}`
- **THEN** its `.mcp.json` entry has `"type": "stdio"` and `"env": {"API_KEY": "${SERVICE_KEY}"}`
