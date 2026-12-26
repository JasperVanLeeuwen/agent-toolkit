# Components: consumer commands

The modules of the [CLI](c4-containers.md) that run in a consumer repository: `init`, `install`,
`upgrade` and `check`. The commands a maintainer runs are in
[the maintainer-commands diagram](c4-components-maintainer-commands.md). Each component is one
module in `agent_toolkit/`, labelled with its file name.

Every arrow is a real import, but only the main ones are drawn, so the diagram stays readable.
Among those left out:
- `cli.py` imports every command, and every command imports `args.py` and `errors.py`;
- `init.py` imports `source.py` to find the toolkit copy it runs from, and `approval.py` to say when
  a source needs approval;
- `offer.py` imports `approval.py`, `manifest.py`, `plan.py`, `source.py`, `mcp.py`, `openspec.py`,
  `frontmatter.py`, `names.py` and `textfiles.py`;
- `plan.py` imports `manifest.py`, `source.py`, `mcp.py` and `textfiles.py`, and `install.py` and
  `check.py` also use `mcp.py` and `textfiles.py` directly;
- `source.py`, `approval.py` and `manifest.py` import `textfiles.py`, and `manifest.py` and `mcp.py`
  import `names.py`;
- `init.py`, `install.py`, `upgrade.py` and `check.py` use `approval.py` to refuse links, and `offer.py` to
  notice them; `cli.py` uses `textfiles.py` to print errors safely.

What the commands touch outside the CLI is in the [container diagram](c4-containers.md):
- the consumer repository: `init` writes the manifest, `install` writes the generated files, the lock and,
  for `upgrade` and chosen items, the manifest, and `install` and `check` read them;
- the git cache, owned by `source.py`.

```mermaid
C4Component
  title Component diagram for the agent-toolkit CLI: consumer commands

  Boundary(commands, "Commands", "") {
    Component(cli, "cli.py", "Python", "Dispatches each command to its module")
    Component(init, "init.py", "Command", "Writes the first manifest")
    Component(upgrade, "upgrade.py", "Command", "Moves the pin through install")
    Component(install, "install.py", "Command", "Writes generated files and the lock")
    Component(check, "check.py", "Command", "Compares disk with the plan")
  }

  Boundary(modules, "Modules they use", "") {
    Component(args, "args.py", "Python", "argparse; used by every command")
    Component(errors, "errors.py", "Python", "Exit codes; used by every command")
    Component(manifest, "manifest.py", "Python", "Manifest and lock")
    Component(source, "source.py", "Python", "Git cache, refs, handover")
    Component(approval, "approval.py", "Python", "Sources that may run, links")
    Component(offer, "offer.py", "Python", "Asks about unselected items")
    Component(plan, "plan.py", "Pure function", "Expected files")
    Component(openspec, "openspec.py", "Python", "Recognises OpenSpec skills")
    Component(frontmatter, "frontmatter.py", "Python", "YAML subset parser")
    Component(textfiles, "textfiles.py", "Python", "Line endings, hashes, markers")
    Component(mcp, "mcp.py", "Python", "servers.json to .mcp.json")
    Component(names, "names.py", "Python", "Name rule; via manifest.py, mcp.py")
  }

  Rel(init, manifest, "writes")
  Rel(upgrade, manifest, "reads the old ref")
  Rel(upgrade, install, "runs")
  Rel(install, manifest, "loads, locks")
  Rel(install, source, "opens snapshot")
  Rel(install, plan, "plans")
  Rel(install, openspec, "skips")
  Rel(install, offer, "settles optional items")
  Rel(check, install, "reuses readers")
  Rel(check, manifest, "loads manifest, lock")
  Rel(check, source, "opens locked commit")
  Rel(check, plan, "plans")
  Rel(source, approval, "asks before fetching")
  Rel(openspec, frontmatter, "")
  Rel(textfiles, frontmatter, "")

  UpdateRelStyle(check, manifest, $offsetY="-45")
  UpdateRelStyle(check, source, $offsetY="-18")
  UpdateRelStyle(install, plan, $offsetY="18")
  UpdateRelStyle(check, plan, $offsetY="-14")
  UpdateRelStyle(install, openspec, $offsetY="45")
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
  OpenSpec skills. It refuses to overwrite a file it did not generate, or one edited by hand,
  unless that file's skill, role or MCP server is named with `--adopt`. Then it shows the diff,
  replaces the copy, and removes the extra files in an adopted skill's folder, in the manifest's
  targets only. It lists the places the toolkit manages, for itself and for `check`, and has
  `approval.py` refuse links in them.
- **[upgrade.py](../../agent_toolkit/upgrade.py)** hands the new ref to `install`'s
  code, which writes it into the manifest, and reports the result.
- **[offer.py](../../agent_toolkit/offer.py)** finds the items the toolkit offers and the manifest does not
  select, and asks a person in a terminal about each, or writes the list for when nobody can answer. Both show
  what a skill needs, from its `compatibility` field, and the list says where in the snapshot an agent can read
  each item. It also compares the needs of selected skills with the repository's copies, so that `install` tells
  new ones once. It writes no file: `install` adds the chosen names to the manifest, and puts its original bytes
  back if the install refuses, fails, or is a dry run.
- **[check.py](../../agent_toolkit/check.py)** loads the manifest and the lock and fails if they
  disagree. It then regenerates the expected files for the locked commit with the same `plan()`
  and compares them with the disk. It writes nothing.
- **[plan.py](../../agent_toolkit/plan.py)** is pure. It reads only the snapshot and the text of
  `AGENTS.md` and `CLAUDE.md` it is given, so `install` and `check` cannot disagree about what
  the files should be.
- **[source.py](../../agent_toolkit/source.py)** keeps a bare repository per source and a snapshot
  per commit in the cache, and holds `handover`, which re-runs a command with the pinned
  commit's own launcher. The [install flow](c4-dynamic-install.md) shows where that happens.
- **[approval.py](../../agent_toolkit/approval.py)** decides which sources may be fetched and run: the
  one the started copy's template names, and those in the user's git configuration
  ([ADR 0005](../adr/0005-run-only-approved-sources.md)). `source.py` asks it before fetching.
  It also finds and refuses links in the repository, without following them.
- **[manifest.py](../../agent_toolkit/manifest.py)** reads and validates `.agents/toolkit.json`
  and `.agents/toolkit.lock.json`. It refuses a ref that is not a plain name. It edits the ref and
  the lists in place, so the rest of the manifest's formatting is kept.
- **[mcp.py](../../agent_toolkit/mcp.py)** turns the neutral definitions in `mcp/servers.json`
  into `.mcp.json` entries, and hashes each entry for the lock.
- **[textfiles.py](../../agent_toolkit/textfiles.py)** compares and hashes text with LF line
  endings, so a CRLF checkout is not drift. It adds the "generated" marker as a comment to each
  file whose type has a comment syntax it knows (Markdown, `#` and `//`), and leaves other files
  unchanged. It also escapes text from the repository before it is printed.
- **[openspec.py](../../agent_toolkit/openspec.py)** recognises OpenSpec skills by name or by
  `metadata.author` ([ADR 0003](../adr/0003-openspec-skills-stay-out.md)). A `SKILL.md` it cannot
  parse counts as one too, so `install` never overwrites a skill it cannot identify.
- **[frontmatter.py](../../agent_toolkit/frontmatter.py)** parses the YAML subset that skills and
  roles use, without a YAML library.
- **[args.py](../../agent_toolkit/args.py)** wraps argparse so that usage errors become
  `UsageError`, and **[errors.py](../../agent_toolkit/errors.py)** defines the errors the CLI
  reports and their exit codes. Every command uses both.
- **[names.py](../../agent_toolkit/names.py)** holds the naming rule; `manifest.py` and `mcp.py`
  use it to check the names in a manifest and in `servers.json`, and `offer.py` to check the names of
  the items it offers.
