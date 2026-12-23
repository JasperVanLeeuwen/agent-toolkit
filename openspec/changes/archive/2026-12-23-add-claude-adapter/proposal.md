# Proposal

## Why

Consumer repos can already receive toolkit content as generated copies, but Claude Code users
also need the toolkit as a Claude plugin, to use its skills and roles in any repository without
copies, pinned to a release tag. The other agents read different places, and those places
change. The toolkit needs per-tool notes that record where each tool looks, checked against its
current docs and dated, so adapters are written from facts and not from memory.

## What Changes

- `generate`: writes from `skills/`, `roles/` and `pyproject.toml`:
  - `.claude-plugin/marketplace.json`, with one plugin (`team-workflow`) whose source is the
    repository root (`./`);
  - `.claude-plugin/plugin.json`, listing every role brief as an agent; skills come from the
    default `skills/` scan;
  - `adapters/claude/settings.json`, the settings snippet consumers paste
    (`extraKnownMarketplaces` with the repository pinned to the release tag, and `enabledPlugins`).
- Plugin settings live in `[tool.agent-toolkit.claude]` in `pyproject.toml`: marketplace name,
  plugin name, owner, GitHub repository.
- `validate`:
  - fails when the generated files differ from what `generate` would write;
  - fails when the repository root holds a file or folder that Claude would load into the
    plugin by default (`hooks/`, `commands/`, `agents/`, `output-styles/`, `bin/`, `monitors/`,
    `.mcp.json`, `.lsp.json`), because the plugin root is the repository root;
  - fails when an `adapters/<tool>/README.md` does not record the docs checked (a URL) and the
    date.
- Adapter notes:
  - `adapters/claude/README.md`: what Claude reads and where, scopes and precedence, the two
    delivery paths (installed copies or the plugin) and when to use which, the settings snippet,
    managed settings (noted only), and Superpowers as an optional add-on showing how Claude
    follows the workflow rules;
  - `adapters/agents/README.md`: the generic `.agents/` target and the tools that read it;
  - stubs for Codex, Cursor, Copilot and Gemini, with the paths their docs give and what could not
    be verified.
- Not in this change: MCP server definitions and their installation. They become their own change
  (`add-mcp`), because they need a neutral format, a merge into a shared `.mcp.json`, and new lock
  and `check` rules.

## Capabilities

### New Capabilities
- `claude-plugin`: the generated Claude marketplace, plugin manifest and settings snippet.
- `adapter-notes`: what each `adapters/<tool>/README.md` records and how it stays tied to the
  tool's current docs.

### Modified Capabilities
- `toolkit-validation`: adds checks for current generated manifests, paths reserved by the
  plugin root, and dated adapter notes.

## Impact

- New module `agent_toolkit/generate.py`, `generate` registered in `cli.py`, new checks in
  `validate.py`.
- New `[tool.agent-toolkit.claude]` table in `pyproject.toml`; new generated files in
  `.claude-plugin/` and `adapters/claude/`.
- New docs under `adapters/`; `docs/roadmap.md` gains the `add-mcp` item.
- No change to `install` or `check`.
