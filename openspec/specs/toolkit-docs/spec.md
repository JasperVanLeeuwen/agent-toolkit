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
5. Workflow
6. Adding a skill
7. Vendoring a skill
8. Adding an adapter

Other sections MAY follow them.

#### Scenario: README headings
- **WHEN** the `##` headings of `README.md` are read in order
- **THEN** the first eight are those sections, in that order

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

### Requirement: Upgrading lists what is left to do
The README's Upgrading section SHALL list what `upgrade` does not do:
- select a newly shipped fragment, skill, role or MCP server that the user did not choose;
- copy a changed hook template again;
- paste changed Claude snippets again;
- keep repository notes pointing at `.agents/toolkit.lock.json` instead of listing generated
  files.

#### Scenario: Upgrade adds a role
- **WHEN** a release ships a new opt-in role and a consumer runs `upgrade` without choosing it
- **THEN** the README has told them to add it later with `install --add`, and not to list the
  generated files in their own notes

### Requirement: Workflow gives the release cycle
The README's Workflow section SHALL say how a change reaches consumers: it is made in this
repository, released as a tag and taken with `upgrade`, and `check` runs before every merge.

#### Scenario: Release cycle
- **WHEN** the Workflow section is read
- **THEN** it names `upgrade` and `check`

### Requirement: Workflow gives the working steps
The README's Workflow section SHALL list the working steps the installed instructions set out
(plan, worktree, test first, evidence, review, merge), naming the fragment or role brief behind
each.

#### Scenario: Working steps
- **WHEN** the Workflow section is read
- **THEN** it names `worktree` and the `reviewer`, `plan-reviewer` and `security-reviewer` roles

### Requirement: Workflow says where fixes go
The README's Workflow section SHALL say that a wrong generated file is fixed in the toolkit, never
in the copy, and that a repository's own rules go in its `AGENTS.md` outside the managed block.

#### Scenario: Fix it here
- **WHEN** the Workflow section is read
- **THEN** it says a generated file is changed in the toolkit and names the managed block

### Requirement: Workflow names the owner review
The README's Workflow table SHALL have an owner review step between the review and the merge,
naming the `workflow` fragment.

#### Scenario: Owner review step
- **WHEN** the Workflow section is read
- **THEN** its table has an "Owner review" row after "Review" and before "Merge"

### Requirement: Workflow says what the owner does
The README's Workflow section SHALL have a "What you do" part that lists what is left to the
person who owns the work: once per repository, once per clone, and for each piece of work (ask,
answer questions, approve the plan, answer prompts, the owner review, pushing), and the occasional
`check` failure and upgrade. It SHALL say that the owner review's approval is the request to merge.

#### Scenario: Owner's part
- **WHEN** the Workflow section is read
- **THEN** it says when the owner approves the plan and the finished work, and that approving in advance ("merge when the review passes") skips the wait

### Requirement: Consumer walkthrough
The toolkit SHALL ship `docs/using-the-toolkit.md` with the sections "What install put in your
repository", "One piece of work, start to finish", "Keeping the setup honest" and "Taking a new
release". The piece of work SHALL say for each step whether the owner or the agent acts and name
the fragment or role brief behind it, including the owner review. The README's Workflow section
SHALL link to it.

#### Scenario: Reading one piece of work
- **WHEN** someone in a consumer repository reads the walkthrough
- **THEN** it tells them when they approve the plan and the finished work, and which steps the agent takes by itself

### Requirement: Docs cover the ready check
The README's Workflow section and `docs/using-the-toolkit.md` SHALL name the `ready` skill at the
evidence step. The README's Adoption section SHALL say to list the repository's test and lint
commands in `.agents/ready.json`, and that those commands run with the user's permissions.

#### Scenario: Setting up a repository
- **WHEN** the Adoption section is read
- **THEN** it names `.agents/ready.json` and shows an example of it

### Requirement: Decision record for skill scripts
`docs/adr/` SHALL hold record **0004**, with the same headings as the other records: a script shipped
in a skill may run the commands a repository lists, while the toolkit's CLI runs only git. Its
alternatives SHALL be running only git, new toolkit commands, and git hooks only. The Status of 0002
SHALL link to it.

#### Scenario: Reading the older record
- **WHEN** ADR 0002 is read
- **THEN** its Status names 0004 as the record that amends it, and its other sections are unchanged

### Requirement: Docs cover bigfoot
The README's "What you do" part and `docs/using-the-toolkit.md` SHALL say how to start bigfoot, that it
asks one round of questions, what still waits for the owner, and that it stops before the merge. They
SHALL say that only an instruction, not a technical lock, keeps an agent from starting it unasked. The
walkthrough SHALL advise against turning permission prompts off for a run.

#### Scenario: Handing over a piece of work
- **WHEN** an owner reads the walkthrough
- **THEN** it shows an example request, such as "bigfoot: add CSV export to the reports page", and what they get back

### Requirement: README shows the logo
`README.md` SHALL show the logo above its `# agent-toolkit` title, using `docs/assets/logo-dark.svg` for
readers with a dark theme and `docs/assets/logo-light.svg` for everyone else, with alternative text. The
title SHALL stay.

#### Scenario: Dark theme
- **WHEN** a reader whose theme is dark opens the README
- **THEN** the logo comes from `docs/assets/logo-dark.svg`

#### Scenario: No theme support
- **WHEN** a viewer ignores the theme choice
- **THEN** the logo comes from `docs/assets/logo-light.svg`

### Requirement: Logo files stand on their own
`logo-light.svg`, `logo-dark.svg` and `icon.svg` in `docs/assets/` SHALL be valid SVG that needs no
installed font and loads nothing from elsewhere. The two logo files SHALL differ only in colour. The icon
SHALL be square.

#### Scenario: Font not installed
- **WHEN** the logo is shown on a machine without the Lexend font
- **THEN** the name looks the same, because its letters are shapes

#### Scenario: One logo file edited
- **WHEN** a shape changes in only one of the two logo files
- **THEN** the tests fail

### Requirement: Decision record for approved sources
`docs/adr/` SHALL hold record **0005**, with the same headings as the other records: the toolkit runs
only sources the user approved. Its alternatives SHALL be an approval file of the toolkit's own,
allowing only the started copy's source, never running the pinned release's code, and asking on the
terminal.

#### Scenario: Reading the record
- **WHEN** ADR 0005 is read
- **THEN** it says why the started copy's template source needs no approval and its folder does

### Requirement: README explains approving a source
The README's Adoption section SHALL say that the official source needs no approval, how to approve
another one, and that approval does not make it safe to work on a branch the user does not trust.

#### Scenario: Team with a fork
- **WHEN** the Adoption section is read
- **THEN** it holds the `agent-toolkit.approvedSource` command

### Requirement: Docs cover the security scan
`README.md` and `docs/using-the-toolkit.md` SHALL say what the `security-scan` skill does, that it is not
selected by default, how to turn it on, and that the toolkit does not install scanners. Both SHALL name and link
the scanners the skill recommends, and say what each is useful for.

#### Scenario: Turning it on
- **WHEN** a consumer reads the README
- **THEN** they find that they add `security-scan` to `skills`, run `install`, and install the scanners themselves

#### Scenario: Which scanners
- **WHEN** a consumer without dependency files reads the README
- **THEN** they find that Betterleaks is useful for them too, and that OSV-Scanner is for repositories with
  dependency files

### Requirement: Docs cover optional items
The README's Adoption and Upgrading sections SHALL say that `install` and `upgrade` ask about items the manifest
does not select and the repository does not have, that without a terminal they are listed instead, and that `--add` selects one. The walkthrough
SHALL say that an agent that upgrades asks the person which listed items to add.

#### Scenario: Reader upgrades
- **WHEN** a reader follows the Upgrading section
- **THEN** they learn that they will be asked about new items, and how to add one later

### Requirement: Adding a skill covers what it needs
The README's "Adding a skill" section SHALL say that a skill which needs something the toolkit does not
install names it in the `compatibility` field, in at most 500 characters, and that `install` and `upgrade`
show that text to consumers.

#### Scenario: Skill that needs a program
- **WHEN** a contributor adds a skill that needs a scanner
- **THEN** the "Adding a skill" section has told them to name it in `compatibility`

### Requirement: Docs say when no MCP servers ship
While `mcp/servers.json` defines no servers, the README's Adoption section, the MCP servers section of
`docs/migrating.md` and `mcp/README.md` SHALL say that the toolkit ships none yet. Once it defines one, they
SHALL NOT say so.

#### Scenario: Reader looks for a server to select
- **WHEN** `mcp/servers.json` has an empty `servers` object and a reader follows the Adoption section
- **THEN** they learn that there is no server to list under `mcp` yet

#### Scenario: First server is added
- **WHEN** a change adds a server to `mcp/servers.json` and leaves the docs as they are
- **THEN** the test suite fails
