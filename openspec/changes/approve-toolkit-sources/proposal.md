# Proposal

## Why

`check`, `install` and `upgrade` run the code of whatever toolkit `.agents/toolkit.json` names. That
file is part of the repository, so a branch can point it, and the lock, at a toolkit its author
controls. Whoever then runs `check` there, by hand or in a hook, runs that author's code with their
own permissions. A security review reproduced this; v0.6.0 has it too. The changelog now warns about
it, but reading a file before every `check` is not something people keep doing.

## What Changes

- **BREAKING**, for a toolkit from another source only: before anything is fetched, the toolkit
  compares the manifest's source with the sources this user approved, and refuses any other. It
  exits 2 and says how to approve it.
- Two sources need no approval, because the user already runs their code:
  - the source named in the started toolkit copy's own `templates/consumer/toolkit.json`;
  - the started toolkit copy itself, when the manifest names its folder.

  So a repository that pins this toolkit's official source, started from a copy of an official
  release, works as before.
- Others are approved once per user, in the user's own git configuration, the way git's
  `safe.directory` works:
  `git config --global --add agent-toolkit.approvedSource <source>`.
- A source inside the consumer repository can never be approved, since a branch controls its content.
- `init --source` says when the source it wrote needs approval.
- ADR 0005 records the decision.

Out of scope: `vendor`, which copies files and runs nothing; the commands in `.agents/ready.json`;
and old toolkit copies, which cannot be fixed from here.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `toolkit-source`: only approved sources are fetched and run.
- `consumer-init`: `init` says when the source needs approval.
- `toolkit-docs`: decision record 0005, and the README on approving a source.

## Impact

- New `agent_toolkit/approval.py`; `agent_toolkit/source.py`, `agent_toolkit/init.py`; tests, whose
  toolkits are local folders and so must be approved in a temporary git configuration.
- `docs/adr/0005-*.md`, the consumer-commands component diagram and the containers page, `README.md`,
  `docs/migrating.md`, `docs/using-the-toolkit.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers with the official source: replace the toolkit copy they start; nothing else.
- Consumers with a fork, a mirror, an SSH address or a local folder: each person approves it once per
  machine, unless they start a copy whose own template names that source.
