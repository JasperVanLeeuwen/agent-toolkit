# Tasks

## 1. Role briefs

- [x] 1.1 Write failing tests in `tests/test_seed_content.py`:
  - the `plan-reviewer` brief has frontmatter, its checks, its ranking, its three verdicts and the
    no-edit rule;
  - the `security-reviewer` brief covers each topic in its requirement, uses the reviewer's
    verdicts and requires an exploit or failure scenario;
  - the template selects `reviewer`, `plan-reviewer` and `security-reviewer`, and the installed
    consumer has both copies of each.

  Verify they fail.
- [x] 1.2 Write `roles/plan-reviewer.md` and `roles/security-reviewer.md`, tool-neutral with no
  relative links, and add them to the template. Run `python agent-toolkit.py generate` and verify
  that the tests pass and `plugin.json` lists all three roles.

## 2. Workflow rules

- [x] 2.1 Write a failing test that `workflow.md` names `plan-reviewer` for large or risky plans
  and `security-reviewer` for authentication, secrets, permissions or untrusted input. Then add
  the lines and verify the test passes.

## 3. Docs

- [x] 3.1 Change "the `reviewer` role" to "the role briefs" in `README.md` and in
  `docs/pilot-migration-prompt.md`. Add the Added lines with an opt-in migration note to
  `CHANGELOG.md`, and the change to `docs/roadmap.md`. Verify `validate` passes.

## 4. Evidence

- [x] 4.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and
  `openspec validate add-plan-and-security-reviewer-roles --strict`. Verify all three pass.

## Workflow follow-up

- Review, archive on the branch, and merge when the owner asks.
