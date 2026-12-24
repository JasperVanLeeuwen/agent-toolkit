# Proposal

## Why

Before a review, an agent has to work out from prose whether a change is ready: right branch, clean
tree, tasks ticked, changelog line, ADR numbers, no secrets, tests run. Those are facts a script can
establish. Working them out by reading costs tokens every time, gives a different result each time,
and lets a review start on a change that was not ready. The owner wants this moved into Python for
every repository that installs the toolkit.

## What Changes

- New skill `ready`: a short `SKILL.md` and `scripts/ready.py`, one standard-library file that
  `install` puts in the consumer. It prints one line per check (PASS, WARN, FAIL or SKIP) and a
  verdict, and exits 1 when a check fails.
- It checks the branch, the working tree, the OpenSpec tasks, the changelog, the ADRs and
  token-like strings in what the branch adds, then runs the commands the repository lists.
- New optional file `.agents/ready.json`, owned by the consumer: its test and lint commands, and
  the base branch if the script should not work it out.
- `instructions/workflow.md` and `roles/reviewer.md` say to run it first where it is installed.
  The rules themselves stay, for repositories without the skill.
- `templates/consumer/toolkit.json` selects `ready`, so new consumers get it. Existing consumers
  add it to `skills` when they upgrade.
- ADR 0004: a script shipped in a skill may run the commands a repository lists. The toolkit's CLI
  still runs only git.
- This repository gets its own `.agents/ready.json`.

Out of scope: judging code or test quality, replacing the review or the owner's approval, preparing
review material and checking diagrams (the next two changes), and release automation.

## Capabilities

### New Capabilities
- `ready-check`: what the readiness script checks, how it reports, and the file that configures it.

### Modified Capabilities
- `seed-content`: the toolkit ships and selects the `ready` skill; the workflow rules and the
  reviewer brief use it.
- `toolkit-docs`: the decision records include 0004, and the README and walkthrough cover `ready`.

## Impact

- New: `skills/ready/`, `docs/adr/0004-*.md`, `.agents/ready.json`, `tests/test_ready.py`.
- Changed: `instructions/workflow.md`, `roles/reviewer.md`, `templates/consumer/toolkit.json`,
  ADR 0002 (its Status only), `AGENTS.md`, `openspec/config.yaml`, `README.md`,
  `docs/using-the-toolkit.md`, `docs/architecture/`, `CHANGELOG.md`, `docs/roadmap.md`, and tests.
- `agent_toolkit/` does not change: `install` already marks, hashes and checks `.py` files in skills.
- Consumers: nothing breaks. Those who want it add `ready` to `skills`, run `install`, and write
  `.agents/ready.json`.
