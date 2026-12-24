## MODIFIED Requirements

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

## ADDED Requirements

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
