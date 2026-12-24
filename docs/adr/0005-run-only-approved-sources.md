# 0005. Run only approved sources

## Status

Accepted, 2026-12-24.

## Context

`check` and `install` hand over to the toolkit release that the consumer repository pins, so that the
result never depends on which copy someone started. That release is named in `.agents/toolkit.json`,
which is part of the repository: a branch can name a toolkit its author controls, and whoever runs
`check` there runs that author's code. The pre-push hook does the same on every push.

## Decision

The toolkit fetches and runs only sources the user approved:

- the source that the started copy's own manifest template names needs no approval, because the user
  already runs that source's code;
- any other source must be a value of `agent-toolkit.approvedSource` in the user's global git
  configuration, which no repository can change;
- a source inside the repository is always refused.

The started copy's folder does need approval. A clone holds more than the version that runs: a
manifest that guesses its path could pin any branch in it.

What is fetched must also be what was approved. Git runs outside the repository, the cache may not
lie inside it, and the pinned commit must be on a branch or tag of the source.

## Alternatives considered

- **An approval file** of the toolkit's own, with a command to fill it. Easier to find, but one more
  file format, location and command. Git's `safe.directory` has made the pattern familiar.
- **Only the started copy's source.** The smallest rule, but it leaves no way out for forks that kept
  the original template, mirrors, SSH addresses and local folders.
- **Never running the pinned release's code.** The result would again depend on the copy each person
  started.
- **Asking on the terminal.** Hooks and agents have no terminal to answer on.

## Consequences

- With the official source and an official release, nothing changes.
- Other sources cost one command per person and per CI job.
- Approving a source trusts everything it publishes, now and later. A branch can still pin an old
  release of it.
- It does not make a branch safe to work on: its tests, hooks and `.agents/ready.json` are its
  author's code too.
- `vendor` needs no approval: it copies files for review and runs nothing.
