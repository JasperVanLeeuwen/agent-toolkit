# Tasks

## 1. The `openspec` fragment

- [x] 1.1 `tests/test_seed_content.py`: tests for the rules on missing specs, bulk conversion and one home per rule. Run them and watch them fail.
- [x] 1.2 `instructions/openspec.md`: add the four rules; the tests from 1.1 pass.

## 2. The migration guide

- [x] 2.1 `tests/test_migration_docs.py`: tests for the last section, its content and the two links to it. Run them and watch them fail.
- [x] 2.2 `docs/migrating.md`: the section, the links and the fragment table's `openspec` row; the tests from 2.1 pass.
- [x] 2.3 `CHANGELOG.md` (Unreleased, Added; migration: none) and the `docs/roadmap.md` row; read them back in the diff.
- [x] 2.4 `README.md`: link the section from Adoption; `validate` finds no broken link.

## 3. Evidence and review

- [ ] 3.1 `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check` and `openspec validate add-openspec-adoption-guidance --strict` all pass.
- [ ] 3.2 Review with `roles/reviewer.md`; fix the findings.

## Workflow follow-up

- Show the owner the findings, the fixes and the evidence; archive on the branch and merge once they approve.
