## OpenSpec

This repository plans its changes with OpenSpec. A change lives in `openspec/changes/<name>/`
(proposal, specs, design and `tasks.md`) and is archived into `openspec/specs/` when it is done.

- Follow the OpenSpec workflow: explore, propose, apply, archive. Work through `tasks.md` in
  order and tick each task when it is done.
- **The OpenSpec skills and marker files belong to OpenSpec.** Skills named `openspec*`, or with
  `author: openspec` in their metadata, and files such as `.agents/skills/.openspec-target` are
  written by the `openspec` command. Never edit them by hand, copy them, move them or delete them.
  To refresh them, run `openspec update`.
- The agent toolkit does not manage them either: `install` and `check` leave them alone.
