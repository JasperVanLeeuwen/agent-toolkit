# Design: add the migration guide and release v0.2.0

## Context

See `proposal.md` (Why). What the guide builds on:

- **`install --migrate-claude-md`** turns `CLAUDE.md` into the `@AGENTS.md` import. It puts the old
  content under `## Migrated from CLAUDE.md` above the managed block (`plan.py`). Sorting that
  section is the one step that needs judgement, so the guide is mostly about it.
- **`install`** refuses to overwrite an unmanaged copy of a selected skill until `--adopt <name>`,
  and shows the diff. It never touches OpenSpec skills or dotfiles it did not create.
- **`add-superpowers-guidance`**, on another session's branch from `ac16be0`, is not merged:
  - it adds `instructions/superpowers.md`, the `superpowers` selection in the manifest template,
    and a pinned Superpowers entry in the Claude settings snippet;
  - it conflicts with `main`'s v0.1.0 changes in `CHANGELOG.md`, `docs/roadmap.md` and
    `templates/consumer/toolkit.json`, where `main` set `ref` to `v0.1.0`.
- **What we know about the pilot repository** is only what the original brief says. It has:
  - all its rules in `CLAUDE.md`, Superpowers rules included;
  - hand copies of `c4-architecture` in both skill folders;
  - seven OpenSpec skills (`openspec`, `openspec-apply-change`, `openspec-archive-change`,
    `openspec-explore`, `openspec-propose`, `openspec-sync-specs`, `openspec-update-change`) and
    `.openspec-target`;
  - its own rule that the migration is an OpenSpec change in a worktree there.

  Nothing else is assumed: no name, stack or commands.

## Goals / Non-Goals

**Goals:**

- The guide works for any repository, and the pilot prompt only adds the pilot's known facts.
- An agent can follow the prompt without this repository's context, and can't do anything
  irreversible without the owner's approval.

**Non-Goals:**

- A `migrate` command. The sorting step is judgement, and the existing commands already do every
  mechanical part.
- Migrating other tools' files, such as `.cursor/rules` or `.github/copilot-instructions.md`. The
  guide has the reader list them in the inventory and leave them. The adapter notes say what each
  tool reads.
- Merging `add-superpowers-guidance`. It is a precondition and is done separately, as its own
  merge.

## Decisions

### D1. The prompt is a separate file, and a test keeps it pinned

- `docs/pilot-migration-prompt.md` holds one fenced block to paste. Any text around it is for the
  owner.
- `tests/test_migration_docs.py` requires every `v<semver>` in the block to equal
  `v<project.version>`. That is the same idea as the manifest template rule: a release cannot
  ship a stale prompt.

*Alternative: a section inside `docs/migrating.md`.* It was rejected for two reasons. The guide
is general and the prompt is not. And a separate file is easier to copy whole.

### D2. The prompt points at the guide; it doesn't repeat it

The prompt tells the agent to read `docs/migrating.md` at the pinned tag in its fetched toolkit
checkout. It then lists only what is particular to the pilot:
- the starting state;
- the OpenSpec-change-in-a-worktree rule;
- the stop points.

This keeps one source of truth, so the prompt stays short enough to paste.

### D3. Sorting rules into three kinds, with Superpowers as a mapped case

There are three kinds: covered by a fragment, a repository fact, and a repository rule. Old
Superpowers rules are a mapped special case: they are covered by the `superpowers` fragment
unless the repository deliberately differs.

- **A table, to make "covered" checkable.** The guide has a table that maps each fragment to the
  topics it covers, so a reader can decide without reading every fragment first.
- **The checklist.** Verify has the reader check each line of the old `CLAUDE.md`, as kept in
  git history. Each line is either covered by a selected fragment, or found in the new
  `AGENTS.md`.

### D4. Hand copies: diff first, then adopt

The guide's commands show the differences between the repo's copies and the toolkit's:

- `git diff --no-index` between each hand copy and the fetched toolkit's
  `skills/c4-architecture`. It works on every system git runs on, unlike `diff -r`, which
  Windows lacks;
- then `install --adopt`, which shows the diff again.

Each difference is decided before adopting: move it upstream, keep it as a repository rule, or
drop it.

### D5. OpenSpec proof: `git diff` on the protected paths

The evidence is:

```
git diff --stat main -- .claude/skills/openspec* .agents/skills/openspec* .agents/skills/.openspec-target
```

It must print nothing. `install`'s own tests already prove this for the fixture. The guide makes
the reader prove it for their repository.

### D6. The release rule: a local run, recorded

- **Remove** `.github/workflows/ci.yml` and the `ToolkitWorkflow` tests in `test_release.py`.
  Keep the consumer template and its tests.
- **The rule** is "every system and Python available, including 3.11". It doesn't name the
  owner's machines.
  - The `Tested:` line in the changelog is the record. A test checks that the line exists for
    the current version.
  - This time, 3.11 comes from Docker on Linux.
- **`v0.1.0`'s changelog section gains its `Tested:` line after the fact.** This edits history
  text, not the tag. It records what was actually run: Windows 3.14 and 3.13, Linux 3.11 and
  3.14, and no macOS.

### D7. v0.2.0 in the same change

- The version bump, the template `ref`, `generate`, the changelog section and its `Tested:` line
  land as the last task group.
- The merge, archive, push and tag follow, as for v0.1.0. Push and tag need approval. The tag
  comes after the recorded local run on the merged `main`.

*Alternative: a separate `prepare-v0-2-0` change.* It was rejected because the release has no
code of its own, just a version bump and records.

## Risks / Trade-offs

- **[`add-superpowers-guidance` is not merged when apply starts]** → Mitigation: task 1.1 checks
  it and stops to ask. The worktree is rebased onto `main` after that merge.
- **[The pilot differs from the brief]**, for example more skills or other tools' files →
  Mitigation: the prompt has the agent take the guide's inventory first. When something is not
  covered, it records it in the change, and asks the owner rather than guessing.
- **[No macOS run before v0.2.0]** → Mitigation: the `Tested:` line says so. Nothing in the
  release is macOS-specific code.
- **[The guide's commands drift from the CLI]** → Mitigation: a test checks that each
  `agent-toolkit.py <command> --option` in the guide is an option the command's `--help`
  lists.

## Migration Plan

No consumer migrates because of this change. Rollback works as for any release before its tag:
revert on `main`. After the tag, ship a patch release.
