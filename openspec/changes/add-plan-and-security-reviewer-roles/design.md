# Design

## Context

- `generate` lists every `roles/*.md` under `agents` in `plugin.json`.
- `validate` checks a role's frontmatter (name equals file name, with a description) and forbids
  relative links.
- `tests/test_seed_content.py` keeps role briefs tool-neutral and checks that the template
  installs and passes `check`.

## Decisions

1. **Two roles, not a "review mode" inside `reviewer`.** Each brief has one job and its own
   trigger in the `description`. That gives agent tools that pick roles by description a clear
   match. Alternative: sections inside `reviewer.md`. Rejected: one long brief, and the plan
   review would happen at the wrong time.
2. **The security reviewer reuses the reviewer's report shape** (verdict line, ranked sections,
   file and line), so the two reports can be read together. It adds one rule: each finding
   comes with an exploit or failure scenario, which keeps out theoretical noise.
3. **The plan reviewer has its own verdicts** (`Ready to build` and so on), because "merge" makes
   no sense for a plan.
4. **The workflow rules are conditional** ("large or risky", "touches authentication…"), so
   small changes don't pay for extra reviews.
5. **The template selects all three roles.** Roles cost nothing until they are used.

## Risks / Trade-offs

- [More agents in the Claude plugin listing] → Accepted: three, each with a clear trigger.
