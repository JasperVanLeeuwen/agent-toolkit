# Tasks

## 1. Tests ready for an installed toolkit

- [x] 1.1 In `tests/test_frontmatter.py`, move the choice of folders out of
  `test_openspec_skills_in_this_repo_parse` into a helper that takes a root. Write a failing test
  for it: given a `tempfile` root with `.claude/skills/openspec-x/` and
  `.claude/skills/c4-architecture/`, it returns only the `openspec-x` file. Then make the helper
  keep only folders whose name starts with `openspec`. Verify both tests pass.
- [x] 1.2 Write `tests/test_self_install.py`, failing because there is no manifest yet:
  `.agents/toolkit.json` exists; its `source` equals `templates/consumer/toolkit.json`'s `source`;
  its `ref` matches `v<digits>.<digits>.<digits>` and has a `## v<ref>` section in `CHANGELOG.md`.
  Cover the branch and unreleased-version cases with fixture text, not with the real file. Verify
  it fails.

## 2. Install the toolkit here

- [x] 2.1 Run `python agent-toolkit.py init` (default template, `v0.5.1`, GitHub source), then
  `install --dry-run` and `install`. Verify the dry run lists the 18 generated files, the
  `AGENTS.md` update and the lock, and that no `openspec*` skill and no `.mcp.json` is touched.
  Verify `tests/test_self_install.py` now passes.
- [x] 2.2 Run `python agent-toolkit.py check` and `validate --strict`. Verify both pass and that
  the plugin-root check does not flag `.claude/agents/`.

## 3. AGENTS.md above the managed block

- [x] 3.1 Rewrite the opening: distributed content reaches this file only through the managed
  block that `install` writes; never copy it in by hand.
- [x] 3.2 Trim "How to work" following the table in design.md. For each line removed, find the
  installed block line that covers it and list the pairs in the review request. Keep
  `docs/architecture/` in "How to work". Verify `tests/test_architecture.py` passes.
- [x] 3.3 "Show the evidence" names `python -m unittest`, `python agent-toolkit.py validate` and
  `python agent-toolkit.py check`. "Releases" ends with: after the tag is pushed, the next change
  runs `upgrade v<version>` here, commits the manifest, lock and generated files, and shows `check`
  passing.
- [x] 3.4 Add the `team-workflow` note (turn the plugin off in this repository, or skills and
  role agents load twice), and list `.agents/toolkit.json` and `.agents/toolkit.lock.json` in the
  layout. Then run `python agent-toolkit.py install` again. Verify `check` still passes, because
  edits outside the block do not count as drift.
- [x] 3.5 Found while running the suite: `tests/test_seed_content.py`'s
  `test_this_repository_has_the_owner_review` wants the hand-written "**Review before merge.**"
  step that 3.2 removes. Make it find the owner review in the managed block's `workflow` text
  instead, and fail on a hand-kept copy. Verify it passes.
- [x] 3.6 Added on the owner's request: a test in `tests/test_self_install.py` that
  `.claude/settings.json` sets the plugin named in `.claude-plugin/marketplace.json` to `false`
  under `enabledPlugins` (seen failing with no file), then the file, and the `AGENTS.md` paragraph
  in place of the per-user note from 3.4. Verify the test passes.
- [x] 3.7 Review fixes: the pin test covers `v0.5.1` against a changelog with only `v0.5.10`
  (seen failing without `\b`); the owner-review test checks that the block comes from
  `instructions/workflow.md` instead of matching its wording (seen failing without it);
  `check` in the Commands table, in "Releases" and in the README's Development section; the
  `.agents/` layout line names the OpenSpec skills; the worktree step is named as the Git rules'
  Conventions. Verify the tests and `check` pass.

## 4. Changelog and roadmap

- [x] 4.1 Add `## Unreleased` to `CHANGELOG.md`, with a line saying this repository now installs
  the toolkit (consumers: nothing to do). Add the change to the Done table in `docs/roadmap.md`
  and update its date. Verify `tests/test_release.py` passes.

## 5. Evidence

- [x] 5.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate dogfood-toolkit --strict`. Verify all
  four pass.

## Workflow follow-up

- Review with the `reviewer` role (now installed as `.claude/agents/reviewer.md`), show the owner
  the findings and evidence, then archive and merge on approval.
