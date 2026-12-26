# Tasks

## 1. Plain refs

- [ ] 1.1 Write failing tests in `tests/test_manifest.py`, `tests/test_upgrade.py` and `tests/test_init.py` for refused and accepted refs, the value not repeated, no git command run and no file changed; change `test_a_ref_holds_no_sentences_for_an_agent` in `tests/test_offer.py` to expect the refusal. Then add the rule to `manifest.py` and check the new ref first in `upgrade.py`. Verify the tests pass.
- [ ] 1.2 Write a failing test that a lock with a refused ref does not stop `install` from a plain one. Verify it passes.

## 2. Links

- [ ] 2.1 Write failing tests in `tests/test_approval.py` for the link search: a linked parent, a linked file, a link deep in a skill folder, a link to nothing, several links in one message, a path with a sentence in it, nothing behind a link opened. Then extend `approval.py`. Verify the tests pass.
- [ ] 2.2 Write failing tests in `tests/test_install.py` and `tests/test_mcp_install.py` for each `consumer-install` scenario, comparing the outside folder before and after; file links run on Linux and are skipped on Windows. Then add the shared list of managed places and use it before the first read and after the questions. Verify the tests pass.
- [ ] 2.3 Write a failing test in `tests/test_handover.py` that an older pinned release is not started when there is a link. Verify it passes.
- [ ] 2.4 Write failing tests in `tests/test_check.py` and `tests/test_init.py` for their scenarios. Then use the same check there. Verify the tests pass.
- [ ] 2.5 Write a failing test in `tests/test_offer.py` that a linked optional item counts as present and is not read. Then change `offer.py`. Verify the test passes.

## 3. Output

- [ ] 3.1 Write failing tests in `tests/test_check.py` and `tests/test_install.py` for a sentence in the source and in the lock's ref, selections and file paths. Then escape them. Verify the tests pass and an ordinary mismatch still reads the same.

## 4. Docs

- [ ] 4.1 Add the changelog lines with migration notes, and describe the link and ref rules in `README.md` (Upgrading), `docs/using-the-toolkit.md` (what to do when `check` names a link) and `docs/migrating.md` (look for links in the inventory). Verify the documentation tests pass.
- [ ] 4.2 Update the module descriptions and imports in `docs/architecture/c4-components-consumer-commands.md`, and `docs/roadmap.md`. Verify `tests/test_architecture.py` passes.

## 5. Evidence

- [ ] 5.1 Repeat the trials in `design.md`, folders on Windows and files on Linux with Python 3.11, and add the new results there. Verify nothing outside the repository changes.
- [ ] 5.2 Run `python -m unittest` on Windows and Linux, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate harden-links-and-output --strict`. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
