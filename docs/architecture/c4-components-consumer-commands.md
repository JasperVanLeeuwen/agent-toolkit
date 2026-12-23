# Components: consumer commands

The modules of the [CLI](c4-containers.md) that run in a consumer repository: `init`, `install`,
`upgrade` and `check`. The commands a maintainer runs are in
[the maintainer-commands diagram](c4-components-maintainer-commands.md). Each component is one
module in `agent_toolkit/`, labelled with its file name.

Every arrow is a real import, but only the main ones are drawn, so the diagram stays readable:
- `cli.py` imports every command;
- every command imports `args.py` and `errors.py`;
- `plan.py` also uses `mcp.py` and `textfiles.py`, and `install.py` and `check.py` use both
  directly.

What the commands touch outside the CLI is in the [container diagram](c4-containers.md): the
consumer repository (read by `install` and `check`, written by `install`) and the git cache
(owned by `source.py`).

```mermaid
C4Component
  title Component diagram for the agent-toolkit CLI: consumer commands

  Boundary(commands, "Commands", "") {
    Component(cli, "cli.py", "Python", "Dispatches each command to its module")
    Component(init, "init.py", "Command", "Writes the first manifest")
    Component(upgrade, "upgrade.py", "Command", "Moves the pin, then installs")
    Component(install, "install.py", "Command", "Writes generated files and the lock")
    Component(check, "check.py", "Command", "Compares disk with the plan")
  }

  Boundary(modules, "Modules they use", "") {
    Component(args, "args.py", "Python", "argparse; used by every command")
    Component(manifest, "manifest.py", "Python", "Manifest and lock")
    Component(source, "source.py", "Python", "Git cache, refs, handover")
    Component(plan, "plan.py", "Pure function", "Expected files")
    Component(openspec, "openspec.py", "Python", "Recognises OpenSpec skills")
    Component(frontmatter, "frontmatter.py", "Python", "YAML subset parser")
    Component(textfiles, "textfiles.py", "Python", "Line endings, hashes, markers")
    Component(mcp, "mcp.py", "Python", "servers.json to .mcp.json")
    Component(errors, "errors.py", "Python", "Exit codes; used by every command")
  }

  Rel(init, manifest, "writes")
  Rel(upgrade, manifest, "sets the ref")
  Rel(upgrade, install, "runs")
  Rel(install, manifest, "loads, locks")
  Rel(install, source, "opens snapshot")
  Rel(install, plan, "plans")
  Rel(install, openspec, "skips")
  Rel(check, install, "reuses readers")
  Rel(check, plan, "plans")
  Rel(check, source, "opens locked commit")
  Rel(openspec, frontmatter, "")
  Rel(textfiles, frontmatter, "")

  UpdateRelStyle(check, source, $offsetY="-45")
  UpdateRelStyle(check, plan, $offsetY="-25")
  UpdateRelStyle(install, openspec, $offsetY="25")
```

## Components

- **[cli.py](../../agent_toolkit/cli.py)** maps each command name to its module's `run`, and turns
  errors into exit codes: 0 ok, 1 check failed, 2 usage error, 3 environment error. The
  [launcher](../../agent-toolkit.py) checks the Python version before importing it.
- **[init.py](../../agent_toolkit/init.py)** copies `templates/consumer/toolkit.json` from the
  toolkit copy it runs from. The template pins that release; `--source` and `--ref` override
  it.
- **[install.py](../../agent_toolkit/install.py)** collects every problem first and changes
  nothing when there is one. It only updates or removes files the lock lists, and never touches
  OpenSpec skills or files it did not generate.
- **[upgrade.py](../../agent_toolkit/upgrade.py)** writes the new ref into the manifest, runs
  `install`, and puts the manifest's original bytes back if `install` refuses, fails, or is a dry
  run.
- **[check.py](../../agent_toolkit/check.py)** regenerates the expected files with the same
  `plan()` and compares them with the disk. It writes nothing.
- **[plan.py](../../agent_toolkit/plan.py)** is pure. It reads only the snapshot and the text of
  `AGENTS.md` and `CLAUDE.md` it is given, so `install` and `check` cannot disagree about what
  the files should be.
- **[source.py](../../agent_toolkit/source.py)** keeps a bare repository per source and a snapshot
  per commit in the cache, and holds `handover`, which re-runs a command with the pinned
  commit's own launcher. The [install flow](c4-dynamic-install.md) shows where that happens.
- **[manifest.py](../../agent_toolkit/manifest.py)** reads and validates `.agents/toolkit.json`
  and `.agents/toolkit.lock.json`. It edits a JSON string value in place, so the rest of the
  manifest's formatting is kept.
- **[mcp.py](../../agent_toolkit/mcp.py)** turns the neutral definitions in `mcp/servers.json`
  into `.mcp.json` entries, and hashes each entry for the lock.
- **[textfiles.py](../../agent_toolkit/textfiles.py)** compares and hashes text with LF line
  endings, so a CRLF checkout is not drift, and adds the "generated" marker to each file.
- **[openspec.py](../../agent_toolkit/openspec.py)** recognises OpenSpec skills by name or by
  `metadata.author` ([ADR 0003](../adr/0003-openspec-skills-stay-out.md)). A `SKILL.md` it cannot
  parse counts as one too, so `install` never overwrites a skill it cannot identify.
- **[frontmatter.py](../../agent_toolkit/frontmatter.py)** parses the YAML subset that skills and
  roles use, without a YAML library.
- **[args.py](../../agent_toolkit/args.py)** wraps argparse so that usage errors become
  `UsageError`, and **[errors.py](../../agent_toolkit/errors.py)** defines the errors the CLI
  reports and their exit codes. Every command uses both.
