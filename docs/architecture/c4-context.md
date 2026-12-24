# System context

Who uses agent-toolkit and which systems it works with. This is the outermost level; the
[container diagram](c4-containers.md) opens up the agent-toolkit box. On the user's machine the
toolkit's CLI runs only one other program, git, to fetch refs and snapshots
([ADR 0002](../adr/0002-python-standard-library-only.md)). A script installed with a skill may also
run the commands the consumer lists
([ADR 0004](../adr/0004-skill-scripts-run-listed-commands.md)). git is the technology of the git
cache in the [container diagram](c4-containers.md), and a box in the
[install flow](c4-dynamic-install.md).

```mermaid
C4Context
  title System context diagram for agent-toolkit

  Person(maintainer, "Toolkit maintainer", "Changes content, vendors skills, releases tags")
  Person(developer, "Consumer developer", "Sets up and checks agent files in their repo")
  System(toolkit, "agent-toolkit", "Shared agent content and the CLI that installs and checks it")
  System_Ext(consumer, "Consumer repository", "Manifest, lock and generated agent files")
  System_Ext(github, "GitHub", "Hosts this repo and its release tags")
  System_Ext(agents, "Coding agent tools", "Read AGENTS.md, skills, roles, .mcp.json")
  System_Ext(claude, "Claude Code", "Installs the team-workflow plugin")
  System_Ext(upstream, "Upstream skill repositories", "Third-party skills, e.g. c4-architecture")

  Rel(maintainer, toolkit, "Changes, validates, releases")
  Rel(developer, toolkit, "Runs install and check")
  Rel(toolkit, consumer, "Writes and checks")
  Rel(toolkit, github, "Is published on")
  Rel(agents, consumer, "Read installed files, run skill scripts")
  Rel(claude, github, "Reads the plugin from")
  Rel(toolkit, upstream, "Vendors from", "git")

  UpdateRelStyle(maintainer, toolkit, $offsetX="-180")
  UpdateRelStyle(developer, toolkit, $offsetX="30", $offsetY="-25")
  UpdateRelStyle(toolkit, consumer, $offsetY="-75")
  UpdateRelStyle(toolkit, upstream, $offsetX="-45")
```

## Elements

- **Toolkit maintainer.** Works in this repository. Changes [content](../../instructions/),
  [vendors](../../vendor/vendor.json) third-party skills, regenerates the Claude plugin files and
  tags releases. The rules are in [AGENTS.md](../../AGENTS.md).
- **Consumer developer.** Runs the CLI in their own repository, from any toolkit copy: the
  commands that work on a pinned release hand over to that release's own code. They own the
  manifest; everything else the toolkit writes there is generated.
- **Consumer repository.** Holds `.agents/toolkit.json` (the manifest), `.agents/toolkit.lock.json`
  (the lock), the managed block in `AGENTS.md`, and the installed skills, roles and `.mcp.json`
  entries. Its developers run `check` before every merge, by hand or in a git hook. Its own
  `.agents/ready.json` lists the commands the `ready` skill's script runs there.
- **Coding agent tools.** Claude Code, Codex, GitHub Copilot, Gemini CLI and Cursor. They are one
  box because the toolkit stays tool-neutral and reaches each one through a thin adapter
  ([ADR 0001](../adr/0001-neutral-core-with-thin-adapters.md)). Where each tool looks is in
  [adapters/](../../adapters/agents/README.md).
- **Claude Code.** Also shown on its own, because it can take the skills and roles as a plugin
  straight from this repository, without `install`
  ([Claude notes](../../adapters/claude/README.md)).
- **GitHub.** Hosts this repository and its release tags, which never move.
- **Upstream skill repositories.** Where `vendor add` and `vendor update` copy skills from, pinned
  to a full commit.
