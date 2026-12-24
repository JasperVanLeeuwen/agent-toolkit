## 1. Tests first

- [x] 1.1 `tests/test_seed_content.py`: the workflow fragment has the owner review (findings, fixes, evidence, approval, approval in advance); the Superpowers fragment's finishing steps show the owner before archive and merge. Watch them fail.
- [x] 1.2 `tests/test_release.py`: the README Workflow table has an "Owner review" row between "Review" and "Merge", naming `workflow`. Watch it fail.

## 2. Text

- [x] 2.1 `instructions/workflow.md`: the owner review bullet after "Get a review before merging or archiving".
- [x] 2.2 `instructions/superpowers.md`: finishing a branch includes showing the owner.
- [x] 2.3 `README.md`: the "Owner review" row.
- [x] 2.4 `AGENTS.md` (How to work, step 5): the owner review for this repository.
- [x] 2.5 `CHANGELOG.md` (Unreleased, Changed; migration: none) and `docs/roadmap.md` row.
- [x] 2.6 `README.md`: the "What you do" part of the Workflow section, with its test in `tests/test_release.py`.

## 3. Evidence and review

- [x] 3.1 `python -m unittest`, `python agent-toolkit.py validate --strict`, `openspec validate add-owner-review-step --strict`.
- [x] 3.2 Review with `roles/reviewer.md`; fix the findings.
- [x] 3.3 Show the owner the findings, the fixes and the evidence; archive and merge when they approve.
