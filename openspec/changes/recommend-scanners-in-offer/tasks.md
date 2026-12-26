# Tasks

## 1. The offer shows what an item needs

- [x] 1.1 Write failing tests in `tests/test_offer.py`: the `Needs:` line in the list and before the question,
  with a link after the first sentence; no line without the field; a value that is not a string or is empty;
  control characters, line breaks and more than 500 characters; a cp1252 pipe. Verify each fails because the
  line is missing.
- [x] 1.2 Read `compatibility` in `offer.py` and print it in `_ask()` and `write_list()`. Verify the tests pass.
- [x] 1.3 Write failing tests in `tests/test_security_scan.py`: the field names and links both scanners, says
  when each is useful and that a person installs them, and matches the section "Choose the scanner". Add one
  that offers the real skill, with and without a terminal. Then add the field to
  `skills/security-scan/SKILL.md`. Verify the tests and `python agent-toolkit.py validate --strict` pass.

## 2. Agents read an item before they advise

- [x] 2.1 Write failing tests in `tests/test_offer.py`: the list says to read an item first and to pass on what
  it needs; the path it gives exists and holds the pinned version, for each kind of item, in a dry run, and when
  an older copy hands over; a cache folder with a space in its name; no text for agents in a terminal. Verify
  they fail.
- [x] 2.2 Print the text and paths in `write_list()`. Verify the tests pass.

## 3. Repositories that already use the skill

- [x] 3.1 Write failing tests in `tests/test_offer.py`: told on the upgrade that adds or changes the text;
  silent on the next run; told for `--add`; not told for an item chosen at a question; a dry run; printed once
  when the pinned release carries the same code; nothing after a refused install. Verify they fail.
- [x] 3.2 Compare the selected skills with the repository's copies in `install.py` before installing, and print the
  result after it. Verify the tests pass.

## 4. Docs

- [x] 4.1 Write failing tests in `tests/test_release.py` and `tests/test_walkthrough.py`: both documents hold
  the names and links from the skill's `compatibility`, and when each scanner is useful. Then update `README.md`
  and `docs/using-the-toolkit.md`. Verify the tests pass.
- [x] 4.2 Update the `offer.py` note in `docs/architecture/c4-components-consumer-commands.md` and step 6 of
  `c4-dynamic-install.md`. Verify `tests/test_architecture.py` passes.
- [x] 4.3 Add a line under Unreleased in `CHANGELOG.md`, with migration notes: start the upgrade from a copy of
  the new release, because a v0.8.0 or v0.9.0 copy shows its own shorter offer. Verify the entry by reading it.

## 5. Review findings

- [x] 5.1 Print the snapshot folder once and as an absolute path, with failing tests first for the length and for a
  relative cache setting. Verify the tests pass.
- [x] 5.2 Add a test that a refusal by the pinned release's own code tells nothing. It passes at once: the
  behaviour was right and untested. Verify it fails without the `succeeded` check in `install.py`.
- [x] 5.3 Say in the spec that copies for the manifest's targets count, and rewrap long lines. Verify by reading.

## 6. Evidence

- [ ] 6.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and
  `openspec validate recommend-scanners-in-offer --strict`. Verify all pass.
- [ ] 6.2 Upgrade a scratch consumer from this branch, with and without a terminal, and record the output for
  the owner.

## Workflow follow-up

- Run the `ready` skill, get a review and a security review (text from the toolkit tree reaches agents), and fix the
  blocking findings.
- Show the owner the findings, the checks and the new output. Archive and merge only after approval.
