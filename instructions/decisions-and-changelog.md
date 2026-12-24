## Decisions and changelog

- **Record lasting decisions as ADRs** in `docs/adr/`, one numbered file each
  (`0001-short-title.md`) with the context, the decision, the alternatives and the consequences.
  A decision is lasting when it is hard to reverse or others will ask why. Never rewrite an
  accepted ADR: supersede it with a new one that links back to it.
- Where the repository uses OpenSpec, the decisions of one change stay in its `design.md`; write
  an ADR only for a decision that outlives the change.
- **Every user-visible change adds a line under `## Unreleased` in `CHANGELOG.md`**, in the same
  change, with migration notes when users must act.
- `install` creates neither `CHANGELOG.md` nor `docs/adr/`. If one is missing, the first change
  that needs it creates it.
