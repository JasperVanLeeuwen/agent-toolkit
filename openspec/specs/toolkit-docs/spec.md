# toolkit-docs Specification

## Purpose

Fixes the documentation every release carries, so a reader can adopt, upgrade and extend the
toolkit, and can see why it is built this way, from the repository alone.

## Requirements

### Requirement: README sections in a fixed order
`README.md` SHALL have these second-level sections, in this order:
1. Principle
2. Layout
3. Adoption
4. Upgrading
5. Adding a skill
6. Vendoring a skill
7. Adding an adapter

Other sections MAY follow them.

#### Scenario: README headings
- **WHEN** the `##` headings of `README.md` are read in order
- **THEN** the first seven are those sections, in that order

### Requirement: Architecture decision records
`docs/adr/` SHALL hold numbered decision records, each with the headings Status, Context,
Decision, Alternatives considered and Consequences:
- **0001**, the neutral core with thin adapters: alternatives Claude plugins only, per-repo
  copies, and git submodules;
- **0002**, the Python standard library only: alternatives shell scripts, Node.js, and Python with
  PyPI packages;
- **0003**, OpenSpec skills stay out of the toolkit.

#### Scenario: ADR alternatives
- **WHEN** ADR 0001 is read
- **THEN** its Alternatives considered section discusses Claude plugins only, per-repo copies and
  git submodules, and why each was not chosen

### Requirement: Adoption covers init, install and check
The README's Adoption section SHALL give the commands to:
- fetch the pinned toolkit ref;
- run `init` and `install`;
- run `check` before merging.

It SHALL NOT tell the reader to add a CI workflow file. It SHALL also give the Claude plugin
install commands, which name the generated marketplace and plugin.

#### Scenario: Claude plugin line
- **WHEN** the Adoption section is read
- **THEN** it holds `/plugin marketplace add` with the repository, and `/plugin install` with
  `<plugin>@<marketplace>` as `pyproject.toml` names them

#### Scenario: No workflow file
- **WHEN** the Adoption section is read
- **THEN** it names `check` and does not mention `templates/consumer/ci` or `.github/workflows`
