# Components: maintainer commands

The modules of the [CLI](c4-containers.md) that a maintainer runs in this repository: `validate`,
`generate` and `vendor`. Each one refuses to run anywhere else: `toolkit_root.py` checks for this
repository's `pyproject.toml`. The commands consumers run are in
[the consumer-commands diagram](c4-components-consumer-commands.md). Modules used by both
kinds of command appear in both diagrams, except `args.py` and `errors.py`. Every command uses
those two, and they are drawn only in the consumer diagram.

Every arrow is a real import, but only the main ones are drawn, so the diagram stays readable.
Among those left out:
- `cli.py` imports every command;
- `validate.py` also uses `names.py`, `manifest.py`, `mcp.py` and `plan.py`;
- `generate.py` also uses `names.py` and `textfiles.py`, and `vendor.py` also uses `names.py`;
- between the modules: `textfiles.py` imports `frontmatter.py`, `source.py` imports
  `textfiles.py`, `manifest.py` and `mcp.py` import `names.py`, and `plan.py` imports
  `manifest.py`, `mcp.py`, `source.py` and `textfiles.py`.

What the commands read and write is in the [container diagram](c4-containers.md):
- `validate` checks the toolkit content;
- `generate` writes the Claude plugin files;
- `vendor` writes `skills/<name>/` and `vendor/vendor.json` from upstream repositories that it
  fetches through the git cache, with a hash of every vendored file, which `validate` checks.

```mermaid
C4Component
  title Component diagram for the agent-toolkit CLI: maintainer commands

  Boundary(commands, "Commands", "") {
    Component(cli, "cli.py", "Python", "Dispatches each command to its module")
    Component(validate, "validate.py", "Command", "Checks content and code")
    Component(generate, "generate.py", "Command", "Writes the Claude plugin files")
    Component(vendor, "vendor.py", "Command", "vendor add, update, record")
  }

  Boundary(modules, "Modules they use", "") {
    Component(frontmatter, "frontmatter.py", "Python", "YAML subset parser")
    Component(markdown_links, "markdown_links.py", "Python", "Finds link targets")
    Component(toolkit_root, "toolkit_root.py", "Python", "Is this the toolkit repo?")
    Component(licenses, "licenses.py", "Python", "Which files are licenses")
    Component(source, "source.py", "Python", "Git cache, ref resolution")
    Component(textfiles, "textfiles.py", "Python", "Text detection, line endings, hashes")
    Component(names, "names.py", "Python", "Name rule; validate, generate, vendor")
    Component(manifest, "manifest.py", "Python", "Manifest parser; validate")
    Component(mcp, "mcp.py", "Python", "servers.json rules; validate")
    Component(plan, "plan.py", "Python", "Managed-block markers; validate")
  }

  Rel(validate, frontmatter, "reads frontmatter")
  Rel(validate, markdown_links, "checks links")
  Rel(validate, toolkit_root, "checks root")
  Rel(validate, licenses, "finds licenses")
  Rel(validate, generate, "compares render()")
  Rel(validate, textfiles, "hashes vendored files")
  Rel(generate, toolkit_root, "reads pyproject")
  Rel(vendor, toolkit_root, "checks root")
  Rel(vendor, licenses, "finds license")
  Rel(vendor, source, "fetches upstream")
  Rel(vendor, textfiles, "normalizes, hashes")

  UpdateRelStyle(validate, licenses, $offsetY="-30")
  UpdateRelStyle(generate, toolkit_root, $offsetY="12")
```

## Components

- **[validate.py](../../agent_toolkit/validate.py)** checks what ships, following the
  `toolkit-validation` spec:
  - skills follow the Agent Skills specification;
  - role briefs have frontmatter with a valid name and description, and no relative links;
  - `instructions/core.md` exists, and fragments have no relative links;
  - there are no OpenSpec skills;
  - links work where the content is installed;
  - the standard library only;
  - vendored entries have their provenance and license, and their files match the recorded hashes;
  - the consumer templates work;
  - the plugin files are current, and nothing at the root leaks into the plugin;
  - adapter notes record their sources;
  - MCP definitions name environment variables, never values.
- **[generate.py](../../agent_toolkit/generate.py)** builds the marketplace, the plugin manifest
  and the two settings snippets (full, and recommended plugins only) from `pyproject.toml` and the role briefs. Its `render()` reads but
  never writes, so `validate` can compare its output with the files on disk.
- **[vendor.py](../../agent_toolkit/vendor.py)** copies an upstream folder at a resolved commit
  into `skills/<name>/` and records it, with a hash of every file, in `vendor/vendor.json`.
  `vendor record` re-records the hashes after a change listed in `localChanges`, without fetching.
  Everything is checked in memory first, so a refusal or a dry run writes nothing.
- **[toolkit_root.py](../../agent_toolkit/toolkit_root.py)** loads `pyproject.toml` and refuses
  unless the project is named `agent-toolkit`.
- **[markdown_links.py](../../agent_toolkit/markdown_links.py)** finds inline and reference link
  targets and skips code. `tests/test_architecture.py` uses it to check these pages' links.
- **[licenses.py](../../agent_toolkit/licenses.py)** decides which file names count as a license
  file, the same way for `vendor` and `validate`.
- **[names.py](../../agent_toolkit/names.py)** holds the naming rule for skills, roles and
  fragments. It also keeps names from escaping the folders they are installed into.
- `frontmatter.py`, `manifest.py`, `mcp.py`, `plan.py`, `source.py` and `textfiles.py` are
  described with the [consumer commands](c4-components-consumer-commands.md#components).
  `validate` uses only `plan.py`'s `find_block`, to check the template's managed block.
