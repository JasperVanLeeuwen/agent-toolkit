# Proposal

## Why

The toolkit asks every consumer to keep a C4 model in `docs/architecture/`, and its reviewer
treats a stale diagram as a finding, but the toolkit has no model of its own. A new contributor
has to piece together from the README, the ADRs and `agent_toolkit/`'s imports how the CLI, the
content folders, the per-user git cache and the consumer repository fit together. The parts that
surprise readers have no picture at all: the handover to the pinned ref's own code, and the single
`plan()` that `install` and `check` share.

## What Changes

- New `docs/architecture/`, Mermaid C4 diagrams in the layout the `c4-architecture` skill uses:
  - `README.md`: what each diagram shows and the order to read them in;
  - `c4-context.md`: the toolkit, its maintainers and consumer developers, and the systems around
    it (consumer repositories, the coding agent tools, Claude Code, GitHub, upstream skill
    repositories);
  - `c4-containers.md`: the CLI, the content it ships (templates and vendor provenance included),
    the per-user git cache and the generated Claude plugin files (see design.md, Implementation
    notes, for why it is not split further);
  - `c4-components-consumer-commands.md` and `c4-components-maintainer-commands.md`: the modules of
    `agent_toolkit/`, split by who runs the command (`init`/`install`/`upgrade`/`check` versus
    `validate`/`generate`/`vendor`), so each diagram stays under 20 elements;
  - `c4-dynamic-install.md`: one `install` run, from the manifest through the cache and the
    handover to `plan()` and the lock.
- No deployment diagram: the toolkit is a CLI run from a checkout, so nothing is deployed.
- Tests keep the model in step with the code: every module in `agent_toolkit/` must appear as a
  component, every component labelled as a module must exist, the required diagrams must exist,
  and relative links under `docs/architecture/` must resolve.
- This repository's `AGENTS.md` gains the rule to update the diagrams in the same change, and
  lists `docs/architecture/` in its layout, as does the README.
- Not in this change: installing the toolkit's own `architecture-docs` fragment into this
  repository (it is not a consumer), rendering or syntax-checking Mermaid in tests (that would
  need a non-stdlib renderer), and C4 code-level (level 4) diagrams.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `toolkit-docs`: adds an architecture model in `docs/architecture/`, kept in step with
  `agent_toolkit/` by tests, and an `AGENTS.md` rule to update it.

## Impact

- New `docs/architecture/` (six markdown files).
- Tests: new `tests/test_architecture.py`.
- Docs: `AGENTS.md` (rule and layout), `README.md` (Layout line for `docs/`), `CHANGELOG.md`.
- No code change in `agent_toolkit/`. Consumers are not affected: `docs/` is not installed.
