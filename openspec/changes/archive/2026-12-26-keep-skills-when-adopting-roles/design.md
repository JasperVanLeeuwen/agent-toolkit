# Design

## Context

`decide()` receives the adopted names without their kind. Two places turn a name into skill files:

1. The clean-up loop lists `<skill root>/<name>` for every name and every skill root.
2. The loop over the old lock removes a hand-edited file it no longer generates when the file's item has an
   adopted name, whatever the kind.

## Goals / Non-Goals

**Goals:** `--adopt` removes extra files only from the folders of adopted skills that this install writes.

**Non-Goals:** a way to say "the role, not the skill" when the manifest selects both under one name.
`--adopt` then still means both, as the refusal messages say.

## Decisions

1. **The plan says which folders are adopted.** `result.items` maps each generated path to its kind and name, so
   the adopted folders are the skill folders of the paths whose name is adopted. Role files have no skill
   folder and MCP servers have no path, so neither can add one. Both loops use this set. Checking
   `manifest.skills` in the loops would also work, but would state the kind and the targets a second time.
2. **A skill root that is not a target is not cleaned.** In a target, clean-up is half of replacing a copy: the
   toolkit's files take its place and the diff is shown. Outside the targets nothing is written, so cleaning
   deletes a whole hand copy with no replacement and no diff. Not selecting a target means the toolkit
   leaves that tool's files alone. Rejected: keep cleaning, so that an old copy does not linger. The
   consumer can delete it, and git shows it; a deleted, uncommitted copy cannot be brought back.
3. **Dropping a target keeps working.** Files the lock lists are still removed when unedited. An edited one now
   stops the install also when its name is adopted, for a role as for a skill. That is the existing rule in
   "Removal of deselected items", and the message already says what to do.

## Risks / Trade-offs

- [An unmanaged copy outside the targets stays, and its tool may still load it] → the guide says so.
- [A repository that pins `v0.8.0` or older keeps the bug: a newer copy hands over to the pinned release] → the
  changelog says so, and what to do until the upgrade.
- [`harden-links-and-output` is not merged yet. Its `refuse_managed_links()` guards the folder of every adopted
  name in every skill root because of this bug] → keep that guard, its spec text and
  `test_adopt_outside_the_targets`. It runs before the handover, and the older releases a repository can pin
  still clean those folders, through a link too. Narrowing it would let them delete files outside the
  repository again. Whichever change merges second only corrects the stated reason (the code comment,
  that change's design decision 3 and the test's docstring): older pinned releases, not this one.
