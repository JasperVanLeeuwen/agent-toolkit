# Proposal

## Why

On 2026-12-26 an agent upgraded a repository to v0.9.0 and advised its owner against `security-scan`. The offer
shows only the first sentence of a description, so neither of them saw which scanners the skill recommends, or that
a secrets scan is useful in any repository. The names are in a file the repository gets only after it selects the
skill, and nothing told the agent to read that file first.

## What Changes

- A skill can say what it needs, in the `compatibility` field of the Agent Skills specification. When such a skill
  is offered, `install` and `upgrade` show that text under it, with and without a terminal.
- `security-scan` gets that field. It recommends Betterleaks for secrets (any repository) and OSV-Scanner for
  dependencies (where there are dependency files), links to both, and says that a person installs them.
- The list for agents says where the offered items can be read. It tells the agent to read one before advising for or
  against it, and to pass on what it needs. The person still chooses.
- **For the owner to decide:** a repository that already selects a skill is told once what it needs, when that text is
  new or changed. This is a requirement and a task group of its own (group 3), so it can be dropped.
- `README.md` names both scanners, and so does `docs/using-the-toolkit.md`.

Unchanged: the toolkit installs, downloads and runs no scanner, never waits for input without a terminal, and Enter
means no.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `optional-items`: an offer shows what an item needs; the list tells agents to read an item before advising; a
  selected item's needs are told once.
- `security-scan`: the skill says, outside its body, which scanners it needs.
- `toolkit-docs`: the docs name the scanners.

## Impact

- `agent_toolkit/offer.py`, `agent_toolkit/install.py`, `skills/security-scan/SKILL.md`, `README.md`,
  `docs/using-the-toolkit.md`, `docs/architecture/c4-components-consumer-commands.md`,
  `docs/architecture/c4-dynamic-install.md`, `CHANGELOG.md`, and tests.
- Consumers: more output, no new files or manifest keys. A toolkit copy of v0.8.0 or v0.9.0 prints its own offer, so
  the recommendation appears only when the upgrade is started from a copy of the new release (see `design.md`).
