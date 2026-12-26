# Tasks

## 1. Plain refs

- [ ] 1.1 Write failing tests in `tests/test_manifest.py`, `tests/test_upgrade.py` and `tests/test_init.py` for refused and accepted refs, the value not repeated, no git command run and no file changed; change `test_a_ref_holds_no_sentences_for_an_agent` in `tests/test_offer.py` to expect the refusal. Then add the rule to `manifest.py` and check the new ref first in `upgrade.py`. Verify the tests pass.
- [ ] 1.2 Write a failing test for leaving a refused ref that holds a space: build what an older release left (marker in `AGENTS.md`, generated files and lock), pin a plain ref and install. Then let `plan.py` recognise that marker. Verify the test passes and the text outside the markers is unchanged.

## 2. Links

- [ ] 2.1 Write failing tests in `tests/test_approval.py` for the link search: a linked parent, a linked file, a link deep in a skill folder, a link to nothing, several links in one message, a path with a sentence in it, a long path not cut short, a repository in a folder with a space, nothing behind a link opened. Then extend `approval.py`. Verify the tests pass.
- [ ] 2.2 Write failing tests in `tests/test_install.py` and `tests/test_mcp_install.py` for each `consumer-install` scenario, `--adopt` outside the targets and the lock's `SKILL.md` included, comparing the outside folder before and after; file links run on Linux and are skipped on Windows. Then add the shared list of managed places to `install.py`, load the lock before the source is approved, and use the list in the order of decision 5. Verify the tests pass.
- [ ] 2.3 Write a failing test in `tests/test_handover.py` that neither `install` nor `check` starts an older pinned release when there is a link. Verify it passes.
- [ ] 2.4 Write failing tests in `tests/test_check.py` and `tests/test_init.py` for their scenarios, a manifest that links to nothing included. Then use the same check there. Verify the tests pass.
- [ ] 2.5 Write a failing test in `tests/test_offer.py` that a linked optional item counts as present and is not read: the skills folder, the skill's folder and its `SKILL.md`. Then change `offer.py`. Verify the test passes.

## 3. Output

- [ ] 3.1 Write failing tests in `tests/test_check.py` and `tests/test_install.py` for a sentence in the source, in the lock's ref, commit, selections, file paths and MCP names, and in the name of a file that `--adopt` removes. Then escape them, and refuse the commit in `check`. Verify the tests pass and an ordinary mismatch still reads the same.

- [ ] 3.2 Write failing tests in `tests/test_manifest.py` for a sentence in an unknown key, a target and a skill name. Then escape them. Verify the tests pass and the existing messages for `skils` and `cursor` are unchanged.

## 4. Docs

- [ ] 4.1 Add the changelog lines with migration notes (links, `.venv` in a skill folder, unusual refs, the marker with older releases), and describe the link and ref rules in `README.md` (Upgrading), `docs/using-the-toolkit.md` (what to do when `check` names a link) and `docs/migrating.md` (look for links in the inventory). Verify the documentation tests pass.
- [ ] 4.2 Update the module descriptions and imports in `docs/architecture/c4-components-consumer-commands.md`, the order of steps in `docs/architecture/c4-dynamic-install.md`, and `docs/roadmap.md`. Verify `tests/test_architecture.py` passes.

## 5. Evidence

- [ ] 5.1 Repeat the trials in `design.md`, folders on Windows and files on Linux with Python 3.11, and add the new results there. Verify nothing outside the repository changes.
- [ ] 5.2 Run `python -m unittest` on Windows and Linux, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate harden-links-and-output --strict`. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
