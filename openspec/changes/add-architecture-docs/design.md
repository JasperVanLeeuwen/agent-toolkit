# Design

## Context

- The vendored `c4-architecture` skill (`skills/c4-architecture/SKILL.md`) sets the conventions:
  - Mermaid C4 blocks, one diagram per file, with fixed file names (`c4-context.md`,
    `c4-containers.md`, `c4-components-{feature}.md`, `c4-dynamic-{flow}.md`);
  - context and container diagrams always; component and dynamic diagrams only where they add
    value; fewer than 20 elements per diagram;
  - every element has a name, a technology and a description;
  - arrows go one way and are labelled with verbs.
- The `architecture-docs` fragment sets the same rules for consumers. This repository is not a
  consumer: it has no `.agents/toolkit.json`, and its own rules are in `AGENTS.md`.
- `agent_toolkit/` has 21 modules besides `__init__.py` and `__main__.py`. In one component
  diagram they would break the 20-element limit, which is why the design below uses two.
- Tests use only the standard library. Nothing can parse or render Mermaid without a Node.js
  tool, so tests check structure and names, not syntax.
- `tests/test_release.py` already checks the README and ADR structure (the `toolkit-docs` spec).

## Goals / Non-Goals

**Goals:**
- A newcomer can follow the toolkit from the outside in: who uses it, what it is made of, how the
  CLI is split up, and what one `install` run does.
- The component diagrams cannot quietly fall behind `agent_toolkit/`.

**Non-Goals:**
- No deployment diagram and no code-level (C4 level 4) diagrams.
- No Mermaid syntax check in CI.
- No diagrams of how OpenSpec or Superpowers work inside this repository: those are development
  workflow, not the toolkit's architecture.

## Decisions

### What each diagram holds

**Context** (`c4-context.md`). The system is "agent-toolkit".
- People:
  - toolkit maintainer: changes content, vendors skills, releases;
  - consumer developer: runs `init`, `install`, `upgrade` and `check` in their repository.
- External systems:
  - consumer repository: the manifest, the lock and the generated copies;
  - coding agent tools: they read the installed files;
  - Claude Code: reads the plugin marketplace straight from this repository;
  - GitHub: hosts the repository and release tags, and runs CI;
  - upstream skill repositories: the sources `vendor` copies from;
  - git: the only external program.
- Seven external elements are fine here. The agent tools are a single box, because ADR 0001 keeps
  them behind thin adapters. Their names go in the prose and in the adapter notes.

**Containers** (`c4-containers.md`), inside the system boundary:
- the CLI: `agent-toolkit.py` plus `agent_toolkit/`, Python 3.11 with the standard library only;
- distributed content: `instructions/`, `skills/`, `roles/`, `mcp/`;
- consumer templates: `templates/consumer/`;
- generated Claude plugin files: `.claude-plugin/`, `adapters/claude/settings.json`;
- vendor provenance: `vendor/vendor.json`;
- the toolkit CI: `.github/workflows/ci.yml`.

The per-user git cache (bare repositories and snapshots) is a container drawn on the user's
machine, outside the repository but inside the system: the CLI owns it. The diagram shows the
consumer repository, git, GitHub, Claude Code and the upstream repositories as externals.
Content folders are drawn as `ContainerDb` (files read at a pinned commit). `tests/` and `docs/`
are left out: they are not part of what runs or ships. The prose says so.

**Components**, split by who runs the command:
- `c4-components-consumer-commands.md`:
  - `cli.py`, `init.py`, `install.py`, `upgrade.py`, `check.py`;
  - the helpers they use: `plan.py`, `source.py`, `manifest.py`, `mcp.py`, `textfiles.py`,
    `openspec.py`, `frontmatter.py`;
  - `args.py` and `errors.py` in a "used by every command" boundary with no arrows, so they are
    shown without a line from every module;
  - externals: the consumer repository, the git cache, git.
- `c4-components-maintainer-commands.md`:
  - `cli.py`, `validate.py`, `generate.py`, `vendor.py`;
  - the helpers they use: `frontmatter.py`, `markdown_links.py`, `licenses.py`, `names.py`,
    `toolkit_root.py`, `source.py`, `mcp.py`, `plan.py`, `textfiles.py`;
  - externals: the content folders, the generated plugin files, the upstream repositories.

A module may appear in both diagrams. The arrows follow the real imports listed in each module's
`from agent_toolkit... import` lines, so a reviewer can check them.

**Dynamic** (`c4-dynamic-install.md`), numbered steps:
1. the developer runs `install`;
2. `install` loads the manifest;
3. `install` asks `source` for the pinned commit;
4. `source` resolves the ref and exports the commit with git;
5. the snapshot is unpacked into the cache, or reused; `install` then reads the lock and the
   consumer's `AGENTS.md`, `CLAUDE.md` and `.mcp.json`;
6. `source.handover` re-runs `install` with the snapshot's own launcher if this copy is not that
   commit;
7. `plan()` builds the expected files from the snapshot and the text read in step 5;
8. `install` collects every problem and refuses when there is one, or else writes the files and
   the lock.

The prose then says how `check` differs (it compares the manifest with the lock first, opens the
locked commit, plans without the `CLAUDE.md` choice, and compares instead of writing).
This one diagram explains both commands and the handover, so no separate `check` or `upgrade`
diagram is needed.

### How the tests keep the components honest

New `tests/test_architecture.py`, standard library only:
- **Module coverage.** It collects the second argument of every
  `Component(alias, "label", ...)` line, whatever the alias. Every module file in `agent_toolkit/`
  except `__init__.py` and `__main__.py` must be a label in some `c4-components-*.md`, and every
  `.py` label in any `c4-*.md`, the dynamic diagram included, must be such a module. A missing
  module and a stale label each fail with their name. Component diagrams must be `C4Component`
  blocks.
- **Diagram types.** `c4-context.md` and `c4-containers.md` exist, each with a ```` ```mermaid ````
  block whose first non-blank line is `C4Context` or `C4Container`. Every Mermaid block under
  `docs/architecture/` has a `title` line.
- **Index.** `README.md` links to every `c4-*.md` in the folder.
- **Links.** Relative markdown links in `docs/architecture/*.md` resolve, using the existing
  `agent_toolkit.markdown_links` helpers.
- **`AGENTS.md` rule.** `AGENTS.md` mentions `docs/architecture/` in its "How to work" section
  and in its layout block.

Alternative considered: put these checks in `validate`. Rejected. `validate` checks content that
ships to consumers, and `docs/` does not ship. A unittest fails the same CI job and keeps
`validate` focused.

### Links to code

The diagrams' prose links to the modules and folders it describes (for example
`[plan.py](../../agent_toolkit/plan.py)`), so readers can jump to the code and the link test
catches renames as well.

## Implementation notes

Rendering showed that Mermaid 11 and 12 lay out C4 diagrams as a two-column grid, filled in
declaration order, and ignore `UpdateLayoutConfig`. Externals are always placed above a boundary.
The diagrams above were too dense for that layout, so the implementation changes them as follows.
The spec's requirements are unchanged.

- **Context:** git is not a box. The toolkit box has room for only five neighbours, so git is
  named in the prose and drawn in the container diagram, as the technology of the cache
  relationship.
- **Containers:**
  - templates and vendor provenance are part of one "Toolkit content" store;
  - GitHub and the upstream repositories are one "Source repositories" external, which the
    cache mirrors;
  - CI is left out, like `tests/`, and described in the prose;
  - there is no system boundary: colour marks what is inside.
- **Components:**
  - each diagram has two boundaries side by side, commands and the modules they use, so that
    arrows cross the gap between them and never cross a box;
  - only the main imports are drawn, and the prose lists the rest;
  - externals are left out: the container and dynamic diagrams show them.
- **Dynamic:**
  - Mermaid numbers C4Dynamic steps itself, so labels carry no numbers;
  - two relationships with the same pair of elements collapse into one, so each step has its own
    pair;
  - reading the lock and the consumer's files is described in the prose, not drawn as a step.

## Risks / Trade-offs

- **Mermaid C4 is experimental.** GitHub renders it, but the layout is automatic and labels can
  overlap. Mitigation: `UpdateLayoutConfig` and `UpdateRelStyle` offsets where needed, and a
  manual render check on GitHub (or in a Mermaid preview) before merge. That check is a task.
- **Arrows can still go stale.** The tests check which components exist, not the relationships
  between them. Mitigation: the `AGENTS.md` rule, and the reviewer brief already treats stale
  diagrams as a finding. Checking arrows against imports would mean parsing `Rel(...)` lines and
  matching them to the import graph. That is possible, but too strict for diagrams that
  deliberately leave out `args`/`errors` arrows, so it is not done here.
- **Two component diagrams repeat some helpers.** This is accepted, to stay under 20 elements.
