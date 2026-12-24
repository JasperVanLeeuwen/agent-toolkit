## 1. Test first

- [x] 1.1 `tests/test_walkthrough.py`: sections, the files install writes, who does each step and the fragments behind it, `check` and `upgrade`, the README link. Watch it fail.

## 2. Docs

- [x] 2.1 `docs/using-the-toolkit.md`.
- [x] 2.2 README Workflow link; `AGENTS.md` layout line.
- [x] 2.3 `CHANGELOG.md` (Unreleased, Added) and `docs/roadmap.md` row.

## 3. Evidence and review

- [x] 3.1 `python -m unittest`, `python agent-toolkit.py validate --strict`, `openspec validate add-consumer-walkthrough --strict`.
- [ ] 3.2 Review with `roles/reviewer.md`, together with the docs pass stacked on it; fix the findings.
- [ ] 3.3 Owner review; archive and merge when approved.
