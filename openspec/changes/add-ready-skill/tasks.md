# Tasks

## 1. The decision

- [x] 1.1 Extend the ADR test in `tests/test_release.py` with 0004 and its three alternatives. Verify it fails.
- [x] 1.2 Write `docs/adr/0004-skill-scripts-run-listed-commands.md`; link it from ADR 0002's Status; add the exception to `AGENTS.md` (hard rules) and `openspec/config.yaml`. Verify the ADR test passes.

## 2. Report, base and configuration

- [ ] 2.1 Write failing tests in `tests/test_ready.py`, running the script as a subprocess in temporary repositories: header, verdict, exit codes 0 to 3, choice of base, missing and invalid `.agents/ready.json`. Verify they fail.
- [ ] 2.2 Create `skills/ready/SKILL.md` and `skills/ready/scripts/ready.py` with the report, base and configuration. Verify the tests and `python agent-toolkit.py validate --strict` pass.

## 3. Repository checks

- [ ] 3.1 Write failing tests for the branch and clean tree checks, including a linked worktree, a detached HEAD and inherited `GIT_DIR`. Implement them. Verify the tests pass.
- [ ] 3.2 Write failing tests for the tasks, changelog and ADR checks, with CRLF files and a change the branch does not touch. Implement them. Verify the tests pass.
- [ ] 3.3 Write failing tests for the secrets check: each kind, a secret removed later, one added in a merge, `allowSecretsIn`, and no part of the match in the output. Implement it. Verify the tests pass.

## 4. Commands

- [ ] 4.1 Write failing tests: pass, fail, cannot start, time-out, order, literal shell characters, `{python}`, a `.cmd` program (Windows only), 40-line tail with a full log outside the repository, and a command that leaves a file. Implement them. Verify the tests pass.
- [ ] 4.2 Document the file format, running the script and reading its result in `skills/ready/SKILL.md`. Verify that a test loads the documented example without a configuration error.

## 5. Shipping it

- [ ] 5.1 Write failing tests in `tests/test_seed_content.py`: the template selects `ready`; `workflow` and `reviewer` name it and say what to do without it; the skill installs for both targets, runs from each and passes `check`. Verify they fail.
- [ ] 5.2 Edit `templates/consumer/toolkit.json`, `instructions/workflow.md` and `roles/reviewer.md`. Verify the tests pass.
- [ ] 5.3 Write failing tests in `tests/test_release.py` and `tests/test_walkthrough.py` for the README and walkthrough text, then write it. Verify the tests pass.
- [ ] 5.4 Update `docs/architecture/` (skills hold a script that runs in the consumer), the `AGENTS.md` commands table, `CHANGELOG.md` with a migration note, and `docs/roadmap.md`. Verify `tests/test_architecture.py` passes and the arrows match the design.
- [ ] 5.5 Add this repository's `.agents/ready.json`. Verify that `python skills/ready/scripts/ready.py` runs every listed command on this branch.

## 6. Evidence

- [ ] 6.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate add-ready-skill --strict`. Verify all pass.
- [ ] 6.2 Run `tests/test_ready.py` on Linux with Python 3.11 (Docker). Verify it passes, or record that it was not run.

## Workflow follow-up

- Review with the `reviewer` and `security-reviewer` roles, owner approval, archive, merge.
