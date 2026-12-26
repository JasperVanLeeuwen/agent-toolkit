# MCP server definitions

`servers.json` defines the MCP servers a consumer repository can select. It is tool-neutral and
names the environment variables a server needs, never their values. `validate` enforces this.

The toolkit ships no MCP servers yet: `servers` is empty. The servers below are examples of the format.

## Format

```json
{
  "servers": {
    "github": {
      "description": "GitHub issues and pull requests.",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "GITHUB_TOKEN" }
    },
    "docs": {
      "description": "Team documentation search.",
      "url": "https://docs.example.com/mcp",
      "headers": { "Authorization": "Bearer ${DOCS_TOKEN}" }
    }
  }
}
```

- The server name is lowercase letters, digits and single hyphens. Every server has a
  `description`.
- A **stdio** server has `command`, optional `args`, and optional `env`. Each `env` entry maps the
  variable the server sees to the **name** of the host variable that supplies it. Above, the
  server gets `GITHUB_PERSONAL_ACCESS_TOKEN` with the value of the host's `GITHUB_TOKEN`.
- An **HTTP** server has `url` (`https://`, or `http://localhost` / `http://127.0.0.1`) and
  optional `headers`. Each header value is one `${VAR}` reference, optionally after one word such
  as `Bearer`.
- In `command`, `args` and `url`, write variable references as `${VAR}` or `${VAR:-default}`, the
  form Claude Code expands. A bare `$VAR` is refused.
- Strings that look like credentials (`ghp_…`, `github_pat_…`, `sk-…`, `xoxb-…`, `AKIA…`,
  `AIza…`, private keys) are refused anywhere.
- No other keys are allowed. Add a field to the format, with tests, when a real server needs one.

## In a consumer repository

List servers by name in the manifest's `mcp` list. That needs the `claude` target, since the
servers are written to the repository's `.mcp.json`:

```json
{ "mcp": ["github"], "targets": ["agents", "claude"] }
```

`install` adds each entry to `.mcp.json` as `{"type": "stdio", "command", "args", "env"}` or
`{"type": "http", "url", "headers"}`. It keeps the repository's own servers, and records only
its own entries in the lock. `check` fails when one of those entries is changed by hand.

Each person sets the environment variables on their machine, and approves the servers once in
Claude Code. A repository cannot approve its own servers: see `adapters/claude/README.md`.
