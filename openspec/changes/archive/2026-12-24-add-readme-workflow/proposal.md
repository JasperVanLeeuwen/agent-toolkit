# Proposal

## Why

The README says how to adopt, upgrade and extend the toolkit, but not how it is used once it is
in place: how a change moves from this repository to a consumer, what the installed instructions
ask an agent to do on each piece of work, and what to do when generated content is wrong. A
reader has to piece that together from `AGENTS.md`, the fragments and the role briefs.

## What Changes

- `README.md` gets a `## Workflow` section after `## Upgrading`:
  - the release cycle: change here, release a tag, consumers `upgrade`, `check` before merge;
  - the working steps the installed fragments and role briefs set out, each with the fragment or
    role that describes it;
  - what to do when a generated file is wrong, and where a repository's own rules go.
- The README section order in the `toolkit-docs` spec adds Workflow as the fifth section.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `toolkit-docs`: Workflow joins the fixed README sections, and it must cover the release cycle,
  the working steps and the fix-it-here rule.

## Impact

- Docs only. No code or distributed content changes.
- Tests: `tests/test_release.py`.
- Consumers: nothing to do.
- `clarify-upgrade-and-hook-docs` also edits the end of `## Upgrading`; whichever merges second
  resolves a small conflict there.
