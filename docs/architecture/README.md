# Architecture

agent-toolkit's [C4 model](https://c4model.com), in Mermaid. GitHub renders the diagrams. Read
them from the outside in:

1. [System context](c4-context.md): who uses the toolkit, and the systems around it (consumer
   repositories, the coding agent tools, Claude Code, GitHub, upstream skill repositories).
2. [Containers](c4-containers.md): what it is made of: the CLI, the content it ships, the
   per-user git cache and the generated Claude plugin files.
3. Components of the CLI, one module per component:
   - [consumer commands](c4-components-consumer-commands.md): `init`, `install`, `upgrade`,
     `check` and the modules they use;
   - [maintainer commands](c4-components-maintainer-commands.md): `validate`, `generate`,
     `vendor` and the modules they use.
4. [One `install` run](c4-dynamic-install.md): the numbered steps from the manifest through the
   git cache and the handover to `plan()` and the lock, and how `check` and `upgrade` reuse them.

There is no deployment diagram, because nothing is deployed: the toolkit is a CLI run from a
checkout. The decisions behind the structure are in the [ADRs](../adr/).

## Keeping it current

- The diagrams describe what exists. Planned structure goes in the OpenSpec change's
  `design.md` until it is built.
- A change that adds, removes or renames a module, a container or an external system, or changes
  a relationship shown here, updates these files in the same change
  ([AGENTS.md](../../AGENTS.md)).
- `tests/test_architecture.py` checks that the required diagrams exist, that each has a title,
  that this index links to every diagram, and that relative links resolve. It also checks that
  the component diagrams show every module in `agent_toolkit/`, and that no diagram names a
  module that is gone. It
  cannot check the arrows: those are kept right by review.
- **Order matters when you edit a diagram.** Mermaid (11 and 12) lays out C4 diagrams as a
  two-column grid, filled in the order the elements are declared, and ignores
  `UpdateLayoutConfig`. Each diagram's element order is chosen so that connected boxes are next to
  each other and no arrow crosses a box. The component diagrams put each command's modules in
  the column beside it. `UpdateRelStyle` offsets move labels that would overlap. Render a
  changed diagram before you commit it, for example in an editor's Mermaid preview.
