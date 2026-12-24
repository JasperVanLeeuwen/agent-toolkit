# Proposal

## Why

`check`, `install` and `upgrade` run the code of whatever toolkit `.agents/toolkit.json` names. That
file is part of the repository, so a branch can point it, and the lock, at a toolkit its author
controls. Whoever then runs `check` there, by hand or in a hook, runs that author's code with their
own permissions. A security review reproduced this; v0.6.0 has it too. The plan review found three
more ways to the same result: a folder on the branch named like an SSH address, a cache kept inside
the repository, and an unpublished commit in a local toolkit clone.

## What Changes

- **BREAKING**, for a toolkit from another source only: before anything is fetched, the toolkit
  compares the manifest's source with the sources this user approved, and refuses any other. It
  exits 2 and says how to approve it.
- The source named in the started copy's own `templates/consumer/toolkit.json` needs no approval,
  because the user already runs its code. So a repository that pins the official source, started
  from a copy of an official release, works as before.
- Others, local folders included, are approved once per user, in the user's own git configuration,
  the way git's `safe.directory` works:
  `git config --global --add agent-toolkit.approvedSource <source>`.
- A source inside the repository can never be approved, since a branch controls its content.
  `file://` addresses are refused: name the folder instead.
- **BREAKING**: a cache folder inside the repository is refused.
- What is fetched is what was approved: an address is never read from a folder with that name, and
  only commits on a branch or tag of the source can be pinned.
- `init --source` says when the source it wrote needs approval.
- ADR 0005 records the decision.

Out of scope: approval for `vendor`, which copies files and runs nothing; the commands in
`.agents/ready.json`; and old toolkit copies, which cannot be fixed from here.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `toolkit-source`: only approved sources are fetched and run, from a cache outside the repository.
- `consumer-init`: `init` says when the source needs approval.
- `toolkit-docs`: decision record 0005, and the README on approving a source.

## Impact

- New `agent_toolkit/approval.py`; `agent_toolkit/source.py`, `agent_toolkit/init.py`; tests, whose
  toolkits are local folders and so must be approved in a temporary git configuration.
- `docs/adr/0005-*.md`, the consumer-commands component diagram and the containers page, `README.md`,
  `AGENTS.md` (trying a change in a scratch consumer), `docs/migrating.md`,
  `docs/using-the-toolkit.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers with the official source: replace the toolkit copy they start; nothing else.
- Consumers with a fork, a mirror, an SSH address or a local folder: each person, and each CI job,
  approves it, unless they start a copy whose own template names that source.
- CI jobs that keep the toolkit cache inside the checkout: move it outside.
