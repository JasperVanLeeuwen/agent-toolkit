# Containers

What agent-toolkit is made of. Blue boxes are the toolkit's containers and grey boxes are outside
it. Everything blue except the git cache lives in this repository. The CLI's modules are in the
component diagrams for [consumer commands](c4-components-consumer-commands.md) and
[maintainer commands](c4-components-maintainer-commands.md).

```mermaid
C4Container
  title Container diagram for agent-toolkit

  Person(maintainer, "Toolkit maintainer", "Changes content, releases")
  Person(developer, "Consumer developer", "Installs and checks agent files")
  Container(cli, "CLI", "Python 3.11, standard library", "agent-toolkit.py and agent_toolkit/")
  System_Ext(consumer, "Consumer repository", "Manifest, lock, generated files")
  ContainerDb(content, "Toolkit content", "Markdown, JSON, YAML, Python", "instructions/ skills/ roles/ mcp/ templates/ vendor/")
  ContainerDb(cache, "Git cache", "Bare repos, snapshots", "Per user, outside any repo")
  System_Ext(sources, "Source repositories", "This repo on GitHub; upstream skill repos")
  ContainerDb(plugin, "Claude plugin files", "JSON, generated", ".claude-plugin/ and the settings snippet")
  System_Ext(claude, "Claude Code", "Plugin user")

  Rel(maintainer, cli, "validate, generate, vendor")
  Rel(developer, cli, "init, install, upgrade, check")
  Rel(cli, consumer, "Writes and compares")
  Rel(cli, content, "Reads")
  Rel(cli, cache, "Fetches into, reads", "git")
  Rel(cache, sources, "Mirrors", "git fetch")
  Rel(cli, plugin, "Generates")
  Rel(claude, plugin, "Reads")

  UpdateRelStyle(maintainer, cli, $offsetX="-160")
  UpdateRelStyle(developer, cli, $offsetX="30", $offsetY="-25")
  UpdateRelStyle(cli, consumer, $offsetY="-75")
  UpdateRelStyle(cli, plugin, $offsetX="-30")
  UpdateRelStyle(cache, sources, $offsetX="-80", $offsetY="-10")
```

## Containers

- **CLI.** The [launcher](../../agent-toolkit.py) checks the Python version and runs
  [agent_toolkit/](../../agent_toolkit/cli.py). It uses only the standard library
  ([ADR 0002](../adr/0002-python-standard-library-only.md)), and git is the only program it runs.
  Which copy of the content it reads depends on the command:
  - `install` and `check` read the snapshot of the consumer's pinned commit in the git cache;
  - `init` reads the manifest template from the toolkit copy it runs from;
  - `validate`, `generate` and `vendor` work on this repository's working tree.
- **Toolkit content.** The files that ship, in tool-neutral formats
  ([ADR 0001](../adr/0001-neutral-core-with-thin-adapters.md)):
  - [instructions/](../../instructions/core.md): `AGENTS.md` fragments;
  - [skills/](../../skills/): skills in the Agent Skills format. A skill can hold a script, such as
    [ready.py](../../skills/ready/scripts/ready.py), which agents run in the consumer repository. The
    CLI copies it and never runs it
    ([ADR 0004](../adr/0004-skill-scripts-run-listed-commands.md));
  - [roles/](../../roles/reviewer.md): role briefs;
  - [mcp/servers.json](../../mcp/servers.json): MCP server definitions;
  - [templates/consumer/](../../templates/consumer/toolkit.json): the manifest `init` writes,
    the `AGENTS.md` `install` starts from, and a pre-push hook that consumers copy by hand;
  - [vendor/vendor.json](../../vendor/vendor.json): the source, commit, license and local changes
    of each vendored skill.

  OpenSpec's skills are never part of it ([ADR 0003](../adr/0003-openspec-skills-stay-out.md)).
- **Git cache.** On the user's machine, outside any repository (`AGENT_TOOLKIT_CACHE`, or the
  platform's cache folder). It holds a bare repository per source and a snapshot per commit:
  - a consumer's source is normally this repository on GitHub;
  - `vendor` adds upstream skill repositories.

  Before `install`, `upgrade` or `check` fetches a consumer's source, the CLI checks that the user
  approved it ([ADR 0005](../adr/0005-run-only-approved-sources.md)). A cache folder inside a
  repository is refused.

  A snapshot is written to a temporary folder and renamed into place, so a half-written one is
  never used.
- **Claude plugin files.** [.claude-plugin/](../../.claude-plugin/marketplace.json),
  [adapters/claude/settings.json](../../adapters/claude/settings.json) and
  [adapters/claude/settings-recommended.json](../../adapters/claude/settings-recommended.json),
  which holds only the recommended plugins. The repository root is the
  plugin root. `generate` writes these files and `validate` fails when they are stale. Claude Code
  reads them from GitHub when someone adds the marketplace.

Left out:
- `tests/`, `docs/` and `openspec/`: they describe and check the toolkit, but nothing runs them in
  a consumer and nothing ships them.
