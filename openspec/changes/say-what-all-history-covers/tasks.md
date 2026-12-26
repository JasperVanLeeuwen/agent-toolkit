# Tasks

## 1. Say what the scan covers

- [x] 1.1 Write a failing test in `tests/test_security_scan.py` for the sentence, and that the command for all history has no
  `--revision`. Verify it fails because the sentence is missing.
- [x] 1.2 Add the sentence to `skills/security-scan/SKILL.md` and a line to `CHANGELOG.md`. Verify the test passes.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and
  `openspec validate say-what-all-history-covers --strict`. Verify all pass.

## Workflow follow-up

- Run `ready`, get a review, then archive and merge once the owner approves.
