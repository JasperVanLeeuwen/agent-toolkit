# Proposal

## Why

An agent that follows the shared rules stops for its owner at least twice (to agree the plan and to
approve the finished work) and at every open choice in between. The owner wants to hand over a piece
of work, answer one round of questions, walk away, and come back to one thing to judge: a branch
that is ready to merge into main.

## What Changes

- New skill `bigfoot`: a playbook (`SKILL.md` only, no script) for one piece of work. It asks one
  round of questions, then plans, builds, checks, reviews, fixes and archives without asking again,
  and ends with a summary that lists every decision it made.
- `instructions/superpowers.md` says that a bigfoot run archives before it shows the owner.
- `instructions/workflow.md` gets one rule: asking for bigfoot by name and answering its questions
  approves the plan, the open choices and the archive on the branch. It does not approve the merge
  unless the owner says so in their own words.
- What still stops the work stays: pushing, publishing, deleting, new dependencies and found secrets.
- `templates/consumer/toolkit.json` selects `bigfoot`, so new consumers get it. It does nothing until
  someone asks for it. Existing consumers add it to `skills` when they upgrade.
- README, walkthrough, migration guide, roadmap and changelog cover it.

Out of scope: merging or pushing, a script that restarts an agent, running several pieces of work at
once, and a technical lock on who can start it (see design.md).

## Capabilities

### New Capabilities
- `bigfoot-mode`: how a bigfoot run starts, what it decides itself, what still stops it, and how it ends.

### Modified Capabilities
- `seed-content`: the toolkit ships and selects the `bigfoot` skill; the workflow rules say what
  asking for it approves, and allow the archive on the branch before the owner review.
- `toolkit-docs`: the README and the walkthrough say how to use it and what it leaves to the owner.

## Impact

- New: `skills/bigfoot/SKILL.md`, `tests/test_bigfoot.py`.
- Changed: `instructions/workflow.md`, `instructions/superpowers.md`, `templates/consumer/toolkit.json`, `README.md`,
  `docs/using-the-toolkit.md`, `docs/migrating.md`, `docs/roadmap.md`, `CHANGELOG.md`, and tests.
- `agent_toolkit/` and the architecture diagrams do not change: no module, container or relationship
  is added.
- Consumers: nothing changes for work done without asking for bigfoot.
- This repository can use it after the next release, when it upgrades its own toolkit.
