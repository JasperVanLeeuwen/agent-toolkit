# Tasks

## 1. Adding an item to the manifest

- [ ] 1.1 Write failing tests in `tests/test_manifest.py` for adding a name to a list: one line, several lines, CRLF, empty list, missing list, a layout that cannot be edited in place. Then write the edit in `manifest.py`. Verify the tests pass.

## 2. Finding the items

- [ ] 2.1 Write failing tests in a new `tests/test_offer.py` for the optional items: all four kinds, `core` and OpenSpec skills left out, MCP only with the `claude` target, descriptions, control characters. Then write `agent_toolkit/offer.py`. Verify the tests pass.

## 3. Asking, listing and --add

- [ ] 3.1 Write failing tests for `install` and `upgrade` with `--add`: added and installed, already selected, unknown and ambiguous names, dry run, refused install restores the manifest. Then write it. Verify the tests pass.
- [ ] 3.2 Write failing tests for the question with a fake terminal: yes, no, Enter, an unclear answer, end of input, Ctrl+C, same commit again. Then write it. Verify the tests pass and nothing changes after an interrupted question.
- [ ] 3.3 Write failing tests for the list: no terminal, dry run, never waits. Then write it. Verify the tests pass.
- [ ] 3.4 Write failing tests in `tests/test_handover.py` for both mixes of old and new: a new copy with an older pinned release, and an older copy with a new one. Then write the handover part. Verify the list is printed once.

## 4. Docs

- [ ] 4.1 Write failing tests in `tests/test_release.py` and `tests/test_walkthrough.py` for the README and walkthrough text, then write it. Verify the tests pass.
- [ ] 4.2 Add `offer.py` to the consumer components diagram and the question to the install flow in `docs/architecture/`. Verify `tests/test_architecture.py` passes.
- [ ] 4.3 Add the `CHANGELOG.md` lines and update `docs/roadmap.md`. Verify `python agent-toolkit.py validate --strict` passes.

## 5. Evidence

- [ ] 5.1 Run a real upgrade in a scratch consumer from `v0.7.0` to this branch, once in a real terminal and once without one, and once starting from the `v0.7.0` copy. Verify the question or the list is shown, and record the results in `design.md`.
- [ ] 5.2 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate offer-optional-items --strict`. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge, then the release.
