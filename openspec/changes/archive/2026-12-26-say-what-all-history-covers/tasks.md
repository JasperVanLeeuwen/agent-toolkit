# Tasks

## 1. Name what the scan leaves out

- [x] 1.1 Extend `test_limits` in `tests/test_security_scan.py` with the line. Verify it fails because the line is missing.
- [x] 1.2 Add the line to `skills/security-scan/SKILL.md` and an entry to `CHANGELOG.md`. Verify the test passes.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and
  `openspec validate say-what-all-history-covers --strict`. Verify all pass.

## Workflow follow-up

- Run `ready`, get a review, then archive and merge once the owner approves.
