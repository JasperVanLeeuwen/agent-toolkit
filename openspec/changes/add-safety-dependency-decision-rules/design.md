# Design

## Context

See proposal.md for the why. Today:
- `install` merges `core` first and then each selected fragment, in the manifest's order.
- `tests/test_seed_content.py` keeps a `FRAGMENTS` list of every shipped fragment. That list
  drives these tests: headings, tool neutrality, the template selecting every fragment with
  `superpowers` last, and the template installing and passing `check`.
- The `seed-content` "Consumer templates" requirement says the template selects every
  instruction fragment the toolkit ships. That holds once the new ones are added to it.

## Goals / Non-Goals

**Goals:**
- Every consumer gets the safety rules, with no opt-in needed.
- The dependency and record-keeping rules are available to consumers who want them, and `init`
  selects them by default.

**Non-Goals:**
- Enforcement: lockfile checks, license scanners, ADR linting.
- Prescribing an ADR template beyond its sections, or a changelog format beyond `## Unreleased`
  and migration notes.

## Decisions

1. **Safety rules go into `core`, not into a separate `safety` fragment.** They apply to every
   agent in every repository, and a consumer should not be able to drop them by mistake. That is
   what `core` is for. The cost is three more bullets in a fragment everyone gets.
   Alternative: an opt-in `safety` fragment. Rejected: opt-in safety is the wrong default, and
   `core` already holds the secrets rule, which is the same kind of rule.

2. **Dependencies and records are opt-in fragments.** Some repositories have no lockfile, no
   changelog or no ADRs on purpose, such as a scratch repository or a dotfiles repository. `init`
   selects both, so new consumers get them unless they drop them, as with `architecture-docs`.

3. **One fragment for ADRs and changelog.** Both answer the same question: what does the next
   person need to know about this change? Both fire at the same moment, when a change is
   finished. Alternative: two fragments. Rejected: each would be two or three lines, and
   consumers would pick one without the other for no gain.

4. **The ADR rule defers to OpenSpec for a change's own decisions.** In an OpenSpec repository,
   `design.md` already records why one change was built the way it was. An ADR is only for a
   decision that outlives the change. Without that line, agents would write both.

5. **Template order.** `dependencies` goes after `git` (rules about the code you add) and
   `decisions-and-changelog` after `architecture-docs` (records kept beside the code). `openspec`
   and `superpowers` stay at the end, because they refer to the rules before them.

6. **Wording stays tool-neutral and conditional.** No agent product names. "Where the
   repository uses OpenSpec" reads correctly when `openspec` is not selected. "The project's way"
   of pinning covers every package manager.

## Risks / Trade-offs

- [`core` grows longer, and every consumer's managed block changes on upgrade] → A short
  "Changed" changelog line names the new `core` rules. `check` will flag the block until the
  consumer runs `install`, which is the normal upgrade path.
- [Agents ask before every dependency, even trivial dev tools] → That is the intent. A repository
  that wants otherwise writes its own rule in Conventions, and the repository's rules win.

## Migration Plan

- Consumers upgrade and run `install`: the new `core` rules land. To get the new fragments, add
  `"dependencies"` and `"decisions-and-changelog"` to `instructions` in `.agents/toolkit.json`.
- Rollback: pin the previous release and run `install`.
