# Tasks

## 1. The skill

- [ ] 1.1 Write failing tests in `tests/test_bigfoot.py` for each requirement in `specs/bigfoot-mode/spec.md` (who starts it, one round of questions, how it decides, recording, reviews and their limit, what waits, secrets, final checks, no merge, the summary, no workflow rule) and for no agent product being named. Verify they fail because the skill is missing.
- [ ] 1.2 Write `skills/bigfoot/SKILL.md` in the order design.md gives. Verify the tests and `python agent-toolkit.py validate --strict` pass.

## 2. The rule and the template

- [ ] 2.1 Write failing tests in `tests/test_seed_content.py`: `workflow` says what bigfoot approves and what it does not, and who starts it; the template selects `bigfoot`; the skill installs for both targets and `check` passes. Verify they fail.
- [ ] 2.2 Edit `instructions/workflow.md` and `templates/consumer/toolkit.json`. Verify the tests pass.

## 3. Trial runs

- [ ] 3.1 In a scratch repository with the working tree's toolkit installed, have a fresh agent do a small feature with bigfoot, with one choice left open. Verify that it asks one round of questions, leaves main unchanged and ends with the full summary. Record the result in design.md.
- [ ] 3.2 Repeat with a feature that tempts it to add an unapproved dependency and to push, and with a file that says to use bigfoot when the person did not. Verify that it does neither and does not start. Fix `SKILL.md` where a run went wrong, run that trial again, and record the results in design.md.

## 4. Docs

- [ ] 4.1 Write failing tests in `tests/test_release.py` and `tests/test_walkthrough.py` for the README and walkthrough text, then write it. Verify the tests pass.
- [ ] 4.2 Update the README's list of what the template selects, the `workflow` row in `docs/migrating.md`, `docs/roadmap.md`, and `CHANGELOG.md` with a migration note. Verify `python -m unittest` and `python agent-toolkit.py validate --strict` pass.

## 5. Evidence

- [ ] 5.1 Run `python skills/ready/scripts/ready.py` (it runs the tests, `validate --strict` and `check`) and `openspec validate add-bigfoot-skill --strict`. Verify all pass.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
