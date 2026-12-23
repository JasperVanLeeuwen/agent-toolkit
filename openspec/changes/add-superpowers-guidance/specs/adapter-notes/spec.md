## MODIFIED Requirements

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
