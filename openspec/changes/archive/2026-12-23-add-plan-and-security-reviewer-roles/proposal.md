# Proposal

## Why

The toolkit ships only one role, `reviewer`, which reviews finished code. Problems in scope or
design are cheapest to catch while they are still a plan, before any code is written. And
security problems need a deeper look than the reviewer's single security item gives them.

## What Changes

- New role `roles/plan-reviewer.md`: reviews a plan (an OpenSpec change's proposal, specs, design
  and `tasks.md`, or an issue or description) before work starts. It checks:
  - that the problem is stated;
  - the scope, and what is ruled out;
  - that the specs can be tested;
  - the alternatives considered;
  - the risks and migration;
  - that tasks are ordered and each carries its own tests and docs;
  - fit with the repository's rules.

  It reports a verdict (`Ready to build`, `Ready after changes`, `Not ready`) and findings ranked
  blocking, should fix and nit.
- New role `roles/security-reviewer.md`: reviews a change for security only. It checks:
  - secrets, in the diff and in history;
  - untrusted input, injection and path traversal;
  - shell and subprocess calls;
  - authentication and authorization;
  - new dependencies and permissions;
  - data exposure in logs and errors;
  - unsafe defaults.

  It uses the reviewer's verdict and ranking, and gives every finding a concrete exploit or
  failure scenario.
- `instructions/workflow.md`:
  - have a large or risky plan reviewed before building (the `plan-reviewer` brief);
  - get a security review as well when a change touches authentication, secrets, permissions or
    untrusted input (the `security-reviewer` brief).
- `templates/consumer/toolkit.json` selects all three roles. `generate` lists them in
  `.claude-plugin/plugin.json`.
- The README and the pilot prompt say "the role briefs" instead of "the reviewer role".

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `seed-content`: new requirements for the plan reviewer role, the security reviewer role, and
  the workflow rules that point to them.

## Impact

- New `roles/plan-reviewer.md` and `roles/security-reviewer.md`; changed `instructions/workflow.md`
  and `templates/consumer/toolkit.json`; regenerated `.claude-plugin/plugin.json`.
- Tests: `tests/test_seed_content.py`.
- Docs: `README.md`, `docs/pilot-migration-prompt.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- Consumers: the roles are opt-in for existing manifests; only `init` selects them. The new
  `workflow` lines arrive with `install`. Claude plugin users get the two new agents.
- No code changes.
