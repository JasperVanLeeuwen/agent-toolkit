## 1. Pass

- [x] 1.1 Read every doc for correctness and wordiness: README, `docs/`, `adapters/`, `mcp/README.md`, `templates/consumer/AGENTS.md`, `instructions/`, `roles/`, `AGENTS.md`.
- [x] 1.2 Tighten the ones listed in the proposal; leave ADRs and released changelog sections.
- [x] 1.3 Changelog line and roadmap row.

## 2. Evidence and review

- [x] 2.1 `python -m unittest`, `python agent-toolkit.py validate --strict`, `openspec validate tighten-docs --strict`.
- [ ] 2.2 Review with `roles/reviewer.md`, together with `add-consumer-walkthrough`; fix the findings.
- [ ] 2.3 Owner review; archive both and merge when approved.
