## OpenSpec

This repository plans its changes with OpenSpec. A change lives in `openspec/changes/<name>/`
(proposal, specs, design and `tasks.md`) and is archived into `openspec/specs/` when it is done.

- Follow the OpenSpec workflow: explore, propose, apply, archive. Work through `tasks.md` in
  order and tick each task when it is done.
- **An area without a spec is not specified yet.** That does not mean it has no rules: read the
  code, tests and docs, and ask when the intent is unclear.
- **Specify what you touch.** When a change affects behaviour that has no spec, its delta specs also
  record the nearby existing behaviour that must survive, as `ADDED` requirements. `MODIFIED` needs
  a requirement that is already in `openspec/specs/`.
- **Do not convert a whole codebase or its documentation into specs** unless the person asks for it.
  When you do backfill, take one area per change, checked against code and tests. Code shows what
  the system does, not what was intended: ask about differences and suspected bugs instead of
  writing them down as requirements.
- **A rule has one home.** Behaviour goes in specs; decisions, architecture and guides stay in their
  own documents. When you archive a change that moves a rule into a spec, replace the rule with a
  link in the document that defined it. Guides for users keep explaining the behaviour.
- **The OpenSpec skills and marker files belong to OpenSpec.** Skills named `openspec*`, or with
  `author: openspec` in their metadata, and files such as `.agents/skills/.openspec-target` are
  written by the `openspec` command. Never edit them by hand, copy them, move them or delete them.
  To refresh them, run `openspec update`.
- The agent toolkit does not manage them either: `install` and `check` leave them alone.
