# Claude Code adapter

Status: working. Installed copies (`install`, target `claude`) and a plugin marketplace
(`generate`).

Docs checked: 2026-12-24

Sources:
- Memory and `CLAUDE.md`: https://code.claude.com/docs/en/memory
- Skills: https://code.claude.com/docs/en/skills
- Subagents: https://code.claude.com/docs/en/sub-agents
- MCP: https://code.claude.com/docs/en/mcp
- Settings and scopes: https://code.claude.com/docs/en/settings and https://code.claude.com/docs/en/settings-reference
- Marketplaces: https://code.claude.com/docs/en/plugin-marketplaces and https://code.claude.com/docs/en/plugins/marketplace-reference
- Plugin manifest: https://code.claude.com/docs/en/plugins-reference
- Installing plugins: https://code.claude.com/docs/en/discover-plugins

## Where Claude Code looks

| What | Where (project scope) | Notes |
| --- | --- | --- |
| Instructions | `CLAUDE.md` | Claude reads `AGENTS.md` by itself only when there is no `CLAUDE.md`, so `install` makes `CLAUDE.md` import it with `@AGENTS.md`. The docs prefer an import to a symlink, especially on Windows. |
| Skills | `.claude/skills/<name>/SKILL.md` | `install` copies selected skills here. |
| Subagents | `.claude/agents/*.md` | Frontmatter needs only `name` and `description`; `install` copies role briefs here. |
| MCP servers | `.mcp.json`, key `mcpServers` | `${VAR}` and `${VAR:-default}` expand in `command`, `args`, `env`, `url` and `headers`. `install` writes the selected servers here (see below). |
| Settings | `.claude/settings.json` (shared), `.claude/settings.local.json` (personal, gitignored) | See scopes below. |

## MCP servers

`install` writes each server the manifest's `mcp` list selects into `.mcp.json`, from the
neutral definitions in `mcp/servers.json` (format in `mcp/README.md`):

- **Entry shape.** Stdio servers get `"type": "stdio"`; HTTP servers get `"type": "http"`.
  Claude reads an entry without `type` as stdio, and treats a `url` without `type` as an error.
- **Ownership.** The repository's own servers and other keys stay as they are. The lock records
  only the toolkit's entries, and `check` verifies only those.
- **Approval.** Claude Code asks each person to approve project servers before using them. A
  repository cannot approve its own: `enableAllProjectMcpServers` and `enabledMcpjsonServers`
  committed in `.claude/settings.json` are ignored in a folder the user has not trusted.
  `disabledMcpjsonServers` rejects a server from any settings file.
- **Credentials.** In a remote server's `url` and `headers`, Claude reads credential variables as
  empty rather than expanding them, so a repository cannot send a user's Claude credentials to a
  server it names. Use a dedicated variable per service.
- **Other readers.** Copilot in VS Code reads the same workspace `.mcp.json`
  (see `adapters/copilot/README.md`).

## Scopes and precedence

Highest first: **managed** (organization policy) > **command line** (`--settings`, one session)
> **project local** (`.claude/settings.local.json`) > **shared project** (`.claude/settings.json`)
> **user** (`~/.claude/settings.json`). List settings such as `permissions.allow` merge across
files; other keys are overridden.

Organization-managed settings exist and win over everything else, including which plugins and
marketplaces are allowed (`strictKnownMarketplaces`). The toolkit does not ship or manage them.

## Two ways to deliver the toolkit

| | Installed copies | Plugin |
| --- | --- | --- |
| How | `.agents/toolkit.json` with target `claude`, then `install` | the marketplace in this repository, pinned by `ref` |
| Pinned by | the lock file (`.agents/toolkit.lock.json`) | the `ref` in settings or in `marketplace add` |
| Checked for drift | yes, `check` fails on drift | no |
| Skill names | `c4-architecture` | `team-workflow:c4-architecture` |
| Best for | consumer repositories | personal use across many repositories |

**Use installed copies in a consumer repository.** `check` verifies them, and everyone who clones
the repo gets the same content without installing anything. **Use the plugin** for your own work
in repositories that do not install the toolkit. **Do not use both in one repository:** every
skill would load twice, once plugin-namespaced.

### Using the plugin

For yourself, in every repository (user scope), pinned to a release tag (`<tag>`, such as
`v0.10.1`):

```
claude plugin marketplace add JasperVanLeeuwen/agent-toolkit#<tag>
claude plugin install team-workflow@agent-toolkit
```

**Which snippet to paste** into a repository's `.claude/settings.json`. Both are generated; paste
the copy from the release you install (`settings.json` pins the toolkit's marketplace to that
release's tag):

- **A repository that installs the toolkit** (target `claude`) pastes
  `adapters/claude/settings-recommended.json`. It holds only the recommended plugins
  (Superpowers).
- **A repository that uses the plugin instead of installing** pastes
  `adapters/claude/settings.json`, which also enables the toolkit's own plugin. In a repository
  that installs the toolkit, that would load every skill twice.

`settings.json` reads as below, with the release's tag for `<tag>`; `settings-recommended.json` is
the same without the `agent-toolkit` entries. Leave the Superpowers entries out if the repository
does not want it.

```json
{
  "extraKnownMarketplaces": {
    "agent-toolkit": {
      "source": {
        "source": "github",
        "repo": "JasperVanLeeuwen/agent-toolkit",
        "ref": "<tag>"
      }
    },
    "superpowers-dev": {
      "source": {
        "source": "github",
        "repo": "obra/superpowers",
        "ref": "522986dabe61efd8bee711a6ffe30df679cf6195"
      }
    }
  },
  "enabledPlugins": {
    "team-workflow@agent-toolkit": true,
    "superpowers@superpowers-dev": true
  }
}
```

Claude Code honours `extraKnownMarketplaces` in a repository only after the workspace trust
dialog. Enabling a plugin in project settings does not install it: each person installs it once.
Third-party marketplaces do not auto-update by default, so the pinned `ref` holds until someone
changes it. To upgrade, paste the new release's snippet.

### How the plugin is built

- The repository root is the plugin root (`"source": "./"` in `.claude-plugin/marketplace.json`).
  Skills come from the default `skills/` scan; `.claude-plugin/plugin.json` lists each role brief
  under `agents`, because that field takes `.md` files, not folders.
- `generate` writes `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`,
  `adapters/claude/settings.json` and, when there are recommended plugins,
  `adapters/claude/settings-recommended.json` from `skills/`, `roles/` and `pyproject.toml`
  (`[project]` and `[tool.agent-toolkit.claude]`). `validate` fails when they are stale.
- Claude loads `hooks/`, `commands/`, `agents/`, `output-styles/`, `bin/`, `monitors/`,
  `.mcp.json` and `.lsp.json` from a plugin root, so `validate` forbids them at this repository's
  root. This repository's `CLAUDE.md` is for toolkit development; Claude does not load a plugin's
  root `CLAUDE.md`, so plugin users never see it.
- Check before each release: `claude plugin validate .` (checked with Claude Code 2.1.357 on
  2026-12-23: passes, with only the expected root-`CLAUDE.md` notice and the directory-listing
  icon warning).

## Superpowers: how Claude follows the workflow rules

[Superpowers](https://github.com/obra/superpowers) (MIT) is a plugin with skills that carry out the
toolkit's workflow rules step by step. The toolkit **recommends** it but does not vendor it or
depend on it: the rules in `instructions/` hold without it.

Superpowers checked: 2026-12-24 (its README, `.claude-plugin/marketplace.json` and tags).

| Toolkit rule (`instructions/`) | Superpowers skill |
| --- | --- |
| Plan before you build | `brainstorming`, `writing-plans`, `executing-plans`, `subagent-driven-development` |
| Write a failing test first | `test-driven-development` |
| Find the root cause before fixing a bug | `systematic-debugging` |
| Show the evidence / show the test output | `verification-before-completion` |
| Get a review before merging or archiving | `requesting-code-review`, `receiving-code-review` |
| Work in a git worktree | `using-git-worktrees` |
| Then show the person who owns the change; archive and merge | `finishing-a-development-branch` |

**The `superpowers` instruction fragment** (`instructions/superpowers.md`, selected in the consumer
template) tells agents which skill to use at each step, and how the skills fit the repository:
- with OpenSpec, the design and the plan go into the OpenSpec change, not `docs/superpowers/`;
- worktrees go where the Git rules say;
- where a skill's default differs from `AGENTS.md`, `AGENTS.md` wins;
- without the skills, agents carry on under the rules and do not ask for an install.

The fragment is tool-neutral: Superpowers also runs in Codex, Cursor, Copilot CLI and Gemini CLI.

**The pin.** The snippets enable `superpowers@superpowers-dev`: the `obra/superpowers`
repository is its own marketplace, named `superpowers-dev`. Despite the name, nothing tracks a
development branch:

- The snippets pin commit `522986dabe61efd8bee711a6ffe30df679cf6195`, the release tag `v7.1.0`.
  They pin the commit, not the tag, because that tag belongs to another repository and can be
  moved. The commit pins the plugin's content too: Superpowers' marketplace lists the plugin with
  `"source": "./"`.
- **A marketplace pinned to a commit needs Claude Code v2.1.324 or later** on every machine that
  loads the snippet (marketplace reference, `ref` field).
- The pin lives in `[[tool.agent-toolkit.claude.recommended-plugins]]` in `pyproject.toml`, and
  `generate` accepts only a full commit SHA there. To move it, look up the new tag's commit
  (`git ls-remote https://github.com/obra/superpowers "refs/tags/<tag>^{}"`), set `ref` to it,
  update the tag in the comment and here, and run `generate`.
- The Superpowers README offers Claude users two other marketplaces
  (`superpowers@claude-plugins-official` and `obra/superpowers-marketplace`). Neither pins a
  release (the second follows the default branch), so the toolkit uses the repository's own.

**Installing it.** Each person installs it once. In a repository with the snippet, trust the
folder so the project entry registers `superpowers-dev`, then run:

```
claude plugin install superpowers@superpowers-dev
```

For yourself in other repositories, register the same commit at user scope:

```
claude plugin marketplace add obra/superpowers#522986dabe61efd8bee711a6ffe30df679cf6195
claude plugin install superpowers@superpowers-dev
```

Claude Code registers a marketplace once, by name, so always register `superpowers-dev` at the
commit: a registration at a tag may stand in for the project's pin. To move a machine that
registered it at `v7.1.0`, run `claude plugin marketplace remove superpowers-dev` (which also
uninstalls its plugins) and register it again as above.

Superpowers brings its own `SessionStart` hook (`hooks/hooks.json` in its repository). It adds
context at the start of a session and blocks nothing; anyone who enables the plugin runs it.

**Install only one copy.** If you already have Superpowers from another marketplace
(`claude-plugins-official` or `superpowers-marketplace`), uninstall that copy first; otherwise
every Superpowers skill loads twice. The toolkit cannot see which plugins a person has installed.
