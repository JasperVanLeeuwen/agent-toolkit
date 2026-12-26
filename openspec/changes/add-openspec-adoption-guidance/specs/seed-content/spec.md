# Spec Delta

## ADDED Requirements

### Requirement: OpenSpec module covers behaviour without a spec
`instructions/openspec.md` SHALL say that an area without a spec is not specified yet, which does
not mean it has no rules. It SHALL tell agents that a change to such behaviour also records, as
`ADDED` requirements, the nearby existing behaviour that must survive.

#### Scenario: Change in an area without a spec
- **WHEN** an agent plans a change to behaviour that no spec describes
- **THEN** the module tells it to read the code, tests and docs, to ask when the intent is unclear,
  and to record the nearby behaviour that must survive as `ADDED`, not `MODIFIED`

### Requirement: OpenSpec module rules out bulk conversion
`instructions/openspec.md` SHALL tell agents not to convert a whole codebase or its documentation
into specs unless the person asks for it, to backfill one area per change, checked against code
and tests, and to ask about differences and suspected bugs instead of writing them down as
requirements.

#### Scenario: Repository that just adopted OpenSpec
- **WHEN** an agent works in a repository with much code and no specs
- **THEN** the module tells it not to generate specs for all of it on its own initiative

#### Scenario: Code and documentation disagree
- **WHEN** an agent backfills an area and its code and documentation disagree
- **THEN** the module tells it to ask, not to write either one down as the requirement

### Requirement: OpenSpec module gives each rule one home
`instructions/openspec.md` SHALL say that behaviour goes in specs while decisions, architecture and
guides stay in their own documents. When a change that moves a rule into a spec is archived, the
document that defined the rule links to the spec instead; guides for users keep explaining the
behaviour.

#### Scenario: Documented rule moves into a spec
- **WHEN** an agent archives a change that moves a rule from a requirements document into a spec
- **THEN** the module tells it to replace the rule in that document with a link to the spec

#### Scenario: User manual explains the same behaviour
- **WHEN** a guide for users explains behaviour that a spec now defines
- **THEN** the module tells the agent to leave the explanation in the guide
