# Design: remove the consumer CI template

## Context

The template is a GitHub Actions workflow, and the owner doesn't use GitHub Actions. See
`proposal.md`. `check` stays the drift guard. Only the advice about where it runs changes.

## Goals / Non-Goals

**Goals:** nothing in the toolkit tells a consumer to add a workflow file.

**Non-Goals:**
- A git hook template, or a template for another CI system. Nobody asked for one.
- Rewording the general mentions of "CI" in the `core` fragment, in `check`'s help text and in
  the ADRs. Those describe where a check can run, and the ADRs record past decisions.

## Decisions

- **Where to run `check`.** The docs say to run it before every merge: by hand, or in a git hook
  (for example `pre-push`) that the repository sets up itself. They name no hook file, because
  the toolkit doesn't ship one.
- **Release as `v0.3.0`.** Removing a shipped file is a removal, so this is a minor release while
  the version is below 1.0. The pilot prompt's pin test forces the prompt to `v0.3.0`.

## Risks / Trade-offs

- **[Drift is no longer caught automatically on push]** → Mitigation: the guide's checklist and
  the pilot prompt's evidence step still require `check` to exit 0 before merging.
