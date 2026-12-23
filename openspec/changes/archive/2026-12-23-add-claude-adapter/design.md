# Design

## Context

Docs checked on 2026-12-23. Claude Code facts were quoted verbatim from code.claude.com:
- **Marketplace file.** `.claude-plugin/marketplace.json` requires `name`, `owner.name` and
  `plugins[]`. A plugin entry needs `name` and `source`. A relative source starts with `./`,
  resolves from the marketplace root, and may be the root itself.
- **Plugin manifest.** `plugin.json` requires only `name`. Component paths start with `./` and
  must stay inside the plugin root. `skills` adds to the default `skills/` scan. `agents` replaces
  the default `agents/` scan and takes individual `.md` files, never directories.
- **Default components.** A plugin also loads its root's `hooks/hooks.json`, `.mcp.json`,
  `.lsp.json`, `commands/`, `output-styles/`, `bin/` and `monitors/`. A `CLAUDE.md` at the plugin
  root is not loaded.
- **Install copies.** Installing from a git marketplace copies the plugin into the plugin cache.
- **Settings.** `extraKnownMarketplaces` maps a name to `{ "source": {...}, "autoUpdate"? }`. A
  `github` source takes `repo` and `ref` ("Branch, tag, or the full lowercase SHA").
  `enabledPlugins` maps `plugin@marketplace` to a Boolean.
- **Project-scope behaviour.** Project-scope marketplaces are honoured only after the workspace
  trust dialog. Enabling a plugin in project settings does not install it: each user installs it.

Other tools (Codex, Copilot, Gemini CLI) were read from their current docs. Codex now redirects
to learn.chatgpt.com, and Gemini CLI's docs carry a banner saying it was replaced by Antigravity
CLI. Every cursor.com/docs page redirected to a different domain, so nothing for Cursor counts as
verified.

## Goals / Non-Goals

**Goals:**
- One `generate` command; `validate` makes a stale manifest a CI failure.
- The plugin serves the same `skills/` and `roles/` that `install` copies, with no second copy
  in the repository.
- Adapter notes are dated and sourced, and `validate` enforces that.

**Non-Goals:**
- MCP (next change, `add-mcp`).
- Generators for Codex, Cursor, Copilot or Gemini: they are stubs, since `.agents/skills/` and
  `AGENTS.md` already reach most of them.
- Calling the `claude` CLI from the toolkit: git stays the only external program. `claude plugin
  validate .` is run by hand as evidence.

## Decisions

- **Plugin root is the repository root (`"source": "./"`).** Skills must live inside the plugin
  root. A `plugins/team-workflow/` folder would need a second generated copy of every skill in this
  repository, or `..` paths, which Claude refuses. The cost: the root must not hold anything Claude
  would load as a plugin component. `validate` reserves those names (see the toolkit-validation
  delta). The OpenSpec skills in `.claude/skills/` are not plugin components, and this repo's
  development `CLAUDE.md` is not loaded by plugin users.
- **Skills by default scan, roles listed.** `plugin.json` names no skills, so a new skill needs no
  regeneration. Roles must be listed one by one, which is the reason `generate` exists.
- **Settings in `[tool.agent-toolkit.claude]`.** Marketplace name, plugin name, owner and GitHub
  repository sit beside the version they combine with. The version comes from `[project]`, so a
  release bump changes the generated files and `validate` forces a regeneration.
- **The snippet is generated** (`adapters/claude/settings.json`), pinned to `v<version>`, so it
  can never name a tag other than the release it ships in.
- **No marker in generated JSON.** JSON has no comments. `validate` comparing bytes with the
  `generate` output is the guard, as for other generated files.
- **Key order is fixed by construction** (dicts built in order), not sorted, so the files read
  naturally: name first.
- **Installed copies are the default for consumer repos**; the plugin is for personal use across
  repositories, or for repos that cannot hold copies. Reason: `check` verifies copies in CI. A
  plugin can only be pinned by a `ref` in settings, which nothing checks, and project-scope plugin
  enabling still needs each user to install it. Using both in one repository loads every skill
  twice (once plugin-namespaced), and the notes say so.
- **`validate` checks adapter notes for a `Docs checked: YYYY-MM-DD` line and an `https://` link**,
  turning the "check the docs before touching an adapter" rule into a CI check.

## Risks / Trade-offs

- [Claude changes a plugin path or reserved name] → The notes carry the date. Running `claude
  plugin validate .` before each release is in the release checklist (next change).
- [A plugin install clones the whole repository, tests included] → Acceptable at this size;
  `sparsePaths` on the marketplace source can trim it later.
- [Unverified Cursor and Gemini facts] → Stubs say so; no generator depends on them.
