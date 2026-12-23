## ADDED Requirements

### Requirement: Architecture model
`docs/architecture/` SHALL hold the toolkit's C4 model in Mermaid. It has a system context
diagram (`c4-context.md`, a `C4Context` block) and a container diagram (`c4-containers.md`, a
`C4Container` block). It also has component diagrams (`c4-components-<part>.md`, `C4Component`)
for the CLI's modules, and a dynamic diagram (`c4-dynamic-install.md`, `C4Dynamic`) for one
`install` run. Each diagram has a title, and the prose beside it explains it.

#### Scenario: Required diagrams
- **WHEN** `docs/architecture/` is read
- **THEN** `c4-context.md` holds a fenced `mermaid` block that starts with `C4Context`, and
  `c4-containers.md` one that starts with `C4Container`

#### Scenario: Every diagram has a title
- **WHEN** any fenced `mermaid` block under `docs/architecture/` is read
- **THEN** it has a `title` line

### Requirement: Architecture index
`docs/architecture/README.md` SHALL link to every diagram file in the folder and say what each
shows, from the outermost level in. Every relative link under `docs/architecture/` SHALL resolve
to a file in the repository.

#### Scenario: Index lists every diagram
- **WHEN** a `c4-*.md` file exists in `docs/architecture/`
- **THEN** `docs/architecture/README.md` links to it

#### Scenario: Broken link
- **WHEN** a diagram file links to a repository path that does not exist
- **THEN** the test suite fails and names the file and the link

### Requirement: Components match the CLI's modules
Every Python module in `agent_toolkit/`, other than `__init__.py` and `__main__.py`, SHALL appear
as a component, labelled with its file name, in at least one component diagram. Every
component labelled with a `.py` file name SHALL name a module that exists. The test suite SHALL
fail when either does not hold.

#### Scenario: Module added without a diagram
- **WHEN** a contributor adds `agent_toolkit/report.py` and no component diagram shows
  `report.py`
- **THEN** `python -m unittest` fails and names `report.py`

#### Scenario: Module removed or renamed
- **WHEN** a component diagram shows `plan.py` and `agent_toolkit/plan.py` no longer exists
- **THEN** `python -m unittest` fails and names the diagram and `plan.py`

### Requirement: Contributors keep the model current
This repository's `AGENTS.md` SHALL tell contributors to update `docs/architecture/` in the same
change whenever they add, remove or rename a module, a container or an external system, or
change a relationship the diagrams show. Its layout SHALL list `docs/architecture/`, and so SHALL
the README's.

#### Scenario: Contributor rules
- **WHEN** `AGENTS.md` is read
- **THEN** it names `docs/architecture/` both as a rule for changes and in its layout
