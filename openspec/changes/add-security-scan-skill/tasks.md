# Tasks

## 1. The skill

- [x] 1.1 Write failing tests in `tests/test_security_scan.py`, in the style of `tests/test_bigfoot.py`: each requirement in `specs/security-scan/spec.md` is stated in its own section, no agent product is named, and the skill folder holds no script. Verify they fail.
- [x] 1.2 Write a failing test that the `ready` script loads the skill's `.agents/ready.json` example without a configuration error. Verify it fails.
- [x] 1.3 Check the documentation of both scanners again and write `skills/security-scan/SKILL.md` with that date. Verify that the tests from 1.1 and 1.2 and `python agent-toolkit.py validate --strict` pass.

## 2. The reviewer brief

- [ ] 2.1 Write a failing test in `tests/test_seed_content.py` for the scan rules in `roles/security-reviewer.md`, then edit the brief. Verify the test passes and that the brief does not depend on the skill.

## 3. Shipping it

- [ ] 3.1 Write tests in `tests/test_seed_content.py`: `security-scan` installs for both targets and passes `check`, and the template does not select it. Verify they pass, and that the install test fails when the skill folder is missing.
- [ ] 3.2 Write failing tests in `tests/test_release.py` and `tests/test_walkthrough.py` for the README and walkthrough text, then write it. Verify the tests pass.
- [ ] 3.3 Add the `CHANGELOG.md` line with how to turn the skill on, and update `docs/roadmap.md`. Verify `python agent-toolkit.py validate --strict` passes.

## 4. Trial runs

- [ ] 4.1 With scanners the owner approved installing, run each documented command in a scratch repository: clean, one new finding, one old finding on the base branch, and an error. Verify the exit codes and the redaction match the skill, and record the versions and results in `design.md`. If the owner does not approve, record there that the commands were not run.
- [ ] 4.2 Have a fresh agent use the skill in scratch repositories: a missing scanner, a fake token in a test, a removed secret, and an old vulnerable package. Verify in git and in its report that it follows the rules, and record the results in `design.md`.

## 5. Evidence

- [ ] 5.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate add-security-scan-skill --strict`. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
