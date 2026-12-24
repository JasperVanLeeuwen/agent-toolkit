# Design

## Context

See proposal.md for the motivation. The facts that shape the approach:

- `install` always writes the managed block at the end of `AGENTS.md` and always includes `core`.
  You can't install skills or roles without the block.
- `validate` skips dot-folders when it walks the tree, so generated copies under `.agents/` and
  `.claude/` are not validated as toolkit content. The trial install showed `validate` still
  passing.
- `.gitattributes` sets `* text=auto eol=lf`, and `check` hashes text with LF line endings, so the
  committed generated files hash the same on every OS.
- `tests/test_architecture.py` splits this repository's `AGENTS.md` on `## ` headings and needs
  `docs/architecture/` in the "How to work" and "Layout" sections. The managed block's own
  `## ` headings (Working agreements, Workflow, ...) do not clash with these names.
- `install` leaves the `openspec*` skills in `.agents/skills/` and `.claude/skills/` alone.

## Goals / Non-Goals

**Goals:**
- Contributors here get the same instructions, skills and role agents a consumer gets from the
  same release.
- Each general rule has one copy, in the managed block.

**Non-Goals:**
- Running work-in-progress toolkit content here. This repository uses the last release, not its
  working tree.
- Any change to `agent_toolkit/`, the fragments, the roles or the templates.
- The pre-push hook (see proposal).

## Decisions

**Pin a release tag from the GitHub source, the way `init` writes it.** The manifest is
`init`'s output unchanged: the GitHub URL and `v0.5.1`.
- *Alternative:* `source` set to this repository and `ref` set to `main`. Rejected: every content
  commit would make `check` fail until `install` runs again, the managed block would change in
  unrelated diffs, and it is not what consumers do.
- *Alternative:* a local-path source. Rejected: the path differs on every machine.

**Keep `init`'s default selection.** All the fragments the template selects, `c4-architecture` and
the three roles, both targets, no MCP. Using the default tests what a new consumer gets.
- *Alternative:* drop `dependencies` and `superpowers`, which matter less here. Rejected: the
  standard-library hard rule is stricter than `dependencies` and doesn't conflict with it.
  `superpowers` says to follow the rules as written when the skills are missing.

**Trim "How to work" by one rule: keep a line only if it names something particular to this
repository.** Each current step maps to the managed block like this:

| Step | What stays above the block |
| --- | --- |
| 1 Plan with OpenSpec | Every change after the scaffold is an OpenSpec change; `tasks.md` is the plan |
| 2 Worktree | The place: `../coding-worktrees/<change>` (the `git` fragment allows a place set here) |
| 3 Test first | Tests are `unittest` in `tests/test_*.py`, build fixture repos with `tempfile`, never touch the real tree or the network |
| 4 Evidence | The commands: `python -m unittest`, `validate`, `check` |
| 5 Review | Nothing beyond the `workflow` fragment; the step goes |
| 6 Changelog | Migration notes when consumers must act, if the `decisions-and-changelog` fragment does not already say so |
| 7 Architecture | The rule as it is: `agent_toolkit/` modules, `tests/test_architecture.py`, `skills/c4-architecture/` |
| 8 Releases | All of it, plus the upgrade step |

The hard rules and the layout are all particular to this repository and stay. The "No secrets"
rule overlaps `core` but is about MCP definitions in this repository, so it stays too.

**Upgrade in the change after the tag.** `upgrade vX.Y.Z` needs the tag to exist. The release
commit is tested and tagged with the old pin, and the next change moves the pin. This keeps the
rule that a tag is made only on a commit that passed.
- *Alternative:* point the manifest at the release commit's SHA before tagging. Rejected: the
  manifest would pin something other than a release tag, against the new pin test.

**Test the pin offline, in a new `tests/test_self_install.py`.** It reads `.agents/toolkit.json`,
the template's `source` and `CHANGELOG.md` headings, and needs no git and no network. `check`
itself needs the source, so it is part of the evidence step, not of the suite.

**Filter the OpenSpec frontmatter test by folder name.** It keeps only folders whose name starts
with `openspec`, the same test ADR 0003 and `validate` use for OpenSpec skills.

## Risks / Trade-offs

- [`check` needs the network or a warm cache, and the suite does not run it] → It is a named
  command in "Show the evidence", and the reviewer checks that its output is shown.
- [Contributors with `team-workflow` enabled would see every skill twice] → A committed
  `.claude/settings.json` sets it to `false`. Project settings take precedence over user
  settings, and the committed file is in every worktree. A `.claude/settings.local.json` would
  not be: on Windows the local file stays in the folder the session starts in.
- [`AGENTS.md` becomes longer for agents to read: about 100 hand-written lines plus about 160
  managed lines] → The trim removes the duplicates, so the total grows less than the block's
  size.
- [A trimmed line turns out not to be covered by the block] → Each removed line is checked
  against the installed block text in the same task, and the reviewer gets the before and after.

## Migration Plan

One branch: `init`, `install`, the test changes and the `AGENTS.md` edit go in together, so `main`
never has a manifest without its lock or a block with duplicate rules. To roll back, revert the
merge. The generated files have no other users.
