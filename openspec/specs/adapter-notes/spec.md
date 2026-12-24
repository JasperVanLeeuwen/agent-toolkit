# adapter-notes Specification

## Purpose

Each agent tool discovers instructions, skills, agents, MCP servers and settings in its own
places, and those places change. Each tool's notes in `adapters/<tool>/README.md` record what
its official docs say, where, and when they were checked, so that adapters are built from
current facts.

## Requirements

### Requirement: Every adapter README records its sources
Each `adapters/<tool>/README.md` SHALL contain a line `Docs checked: YYYY-MM-DD` and at least one
`https://` link to the tool's official documentation.

#### Scenario: Date recorded
- **WHEN** an adapter README is read
- **THEN** it says when its paths were checked and links to the pages they came from

### Requirement: Claude notes
`adapters/claude/README.md` SHALL describe where Claude Code reads instructions, skills,
subagents, MCP servers and settings; the settings scopes and their precedence; and the two ways
to deliver the toolkit (installed copies checked by `check`, or the plugin pinned by `ref`) with
when to use which.

#### Scenario: Choosing a delivery path
- **WHEN** a maintainer reads the Claude notes
- **THEN** they learn that a consumer repo uses installed copies, that the plugin suits personal
  use across repositories, and that using both in one repository loads the skills twice

### Requirement: Claude add-ons and policy
`adapters/claude/README.md` SHALL show the generated settings snippet, note that
organization-managed settings exist and override every other scope, and describe Superpowers as
a recommended add-on: it maps its skills to the workflow rules, names the `superpowers`
instruction fragment and the snippet's entries, says that each person still installs the plugin
once and must first remove a copy from another marketplace, and says the toolkit does not
depend on it.

#### Scenario: Superpowers is optional
- **WHEN** a maintainer reads the Superpowers section
- **THEN** each workflow rule names the Superpowers skill that follows it, the section names the
  `superpowers` fragment and the snippet entries, warns that two copies load every skill twice,
  and says the rules hold without the plugin

### Requirement: Generic agents notes
`adapters/agents/README.md` SHALL list which tools read `AGENTS.md` and `.agents/skills/`, and say
that `.agents/roles/` is the toolkit's own neutral location that no tool reads by itself.

#### Scenario: Tool coverage
- **WHEN** a maintainer reads the agents notes
- **THEN** they see for each documented tool whether it reads `AGENTS.md` and `.agents/skills/`

### Requirement: Stub notes for other tools
`adapters/codex`, `adapters/cursor`, `adapters/copilot` and `adapters/gemini` SHALL each have a
README that marks the adapter as a stub, lists the instruction, skill, agent, MCP and settings
locations its docs give, and states plainly what could not be verified. Each SHALL also say
whether Superpowers is available for that tool, as its README states, with a link to that README
and the date it was read.

#### Scenario: Unverifiable docs
- **WHEN** a tool's docs could not be read on the date checked
- **THEN** its README says so and lists no path as verified

#### Scenario: Superpowers for the tool
- **WHEN** a maintainer reads a stub's notes
- **THEN** they see whether Superpowers is available for that tool and where its install
  instructions are

### Requirement: Claude snippet version floor
`adapters/claude/README.md` SHALL say that the settings snippet pins recommended plugins to a
commit SHA, and that this needs Claude Code v2.1.324 or later on every machine that loads it. It
SHALL name the release tag that each pinned commit comes from, and say how to move the pin.

#### Scenario: Older Claude Code
- **WHEN** a maintainer reads the Superpowers section of the Claude notes
- **THEN** they learn that the pin is commit `522986dabe61efd8bee711a6ffe30df679cf6195` (tag
  `v7.1.0`), and that Claude Code before v2.1.324 can't load a marketplace pinned this way

### Requirement: Claude notes name the snippet for each route
`adapters/claude/README.md` SHALL tell a repository that installs the toolkit with the `claude`
target to paste `adapters/claude/settings-recommended.json`, not `settings.json`. It SHALL say that
`settings.json` also enables the toolkit's own plugin, which would load every installed skill
twice.

#### Scenario: Consumer with installed copies
- **WHEN** a maintainer of a repository that installs the toolkit reads the Claude notes
- **THEN** they are told to paste `settings-recommended.json`, and why not `settings.json`
