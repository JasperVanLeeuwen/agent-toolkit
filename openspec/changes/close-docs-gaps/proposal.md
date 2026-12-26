# Proposal

## Why

A check of all docs against the code at v0.10.0 found one outdated rule and five small gaps:
- `openspec/config.yaml` tells every new task list to run `validate` "once that command exists". It has
  existed since v0.1.0, and the rule leaves out `check`, which `AGENTS.md` asks for as evidence.
- The README's "Adding a skill" does not mention the `compatibility` field, which v0.10.0 shows to consumers
  as what a skill needs.
- The README, `docs/migrating.md` and `mcp/README.md` say how to select a toolkit MCP server, but not that
  the toolkit ships none.
- `AGENTS.md` asks for plain `validate`; the README and `.agents/ready.json` use `validate --strict`.
- The README's layout and the container docs leave the pre-push hook out of the consumer templates.
- The consumer component docs leave `names.py` out of what `offer.py` imports.

## What Changes

- `openspec/config.yaml`: the tasks rule names the three evidence commands.
- `README.md`: `compatibility` under "Adding a skill"; no MCP servers shipped yet, under Adoption; the hook in
  the layout.
- `docs/migrating.md`, `mcp/README.md` and `docs/using-the-toolkit.md`: no MCP servers shipped yet.
- `AGENTS.md`, outside the managed block: `validate --strict` in the commands and the evidence step.
- `docs/architecture/c4-containers.md` and `c4-components-consumer-commands.md`: the hook, and `names.py`.
- A changelog line and a roadmap row.

Left out: whether `docs/pilot-migration-prompt.md` should be retired now that the pilot is done. The owner
decides that separately.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolkit-docs`: the README says how a skill states its needs, and the docs say when no MCP servers ship.

## Impact

Docs and one OpenSpec setting. No code changes, and no distributed content (`instructions/`, `skills/`,
`roles/`). Two tests in `tests/test_release.py`. Consumers: nothing to do.
