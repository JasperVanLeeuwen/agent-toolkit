## Why

The installed workflow brings the person who owns a change in at two points: agreeing on the plan,
and asking for the merge. The review in between is done by a reviewer following the `reviewer`
brief, usually an agent, and nothing says the owner sees its findings, what was done about them,
or the evidence before the change is merged or archived. The owner can ask to merge without having
looked at the result.

## What Changes

- `instructions/workflow.md`: a new step after the review. Before merging or archiving, show the
  owner what the change does, the review's findings and what was done about each, and the test and
  check output; merge or archive only once they approve. The owner can approve in advance (for
  example "merge when the review passes"); the agent then merges when it does and still gives the
  same summary.
- `instructions/superpowers.md`: "finishing a branch" includes showing the owner and waiting for
  their approval, before archive and merge. The approval is the request to merge the Git rules
  wait for, so the owner is not asked twice.
- `docs/migrating.md`: the fragment table's `workflow` row.
- README Workflow table: an "Owner review" row between Review and Merge.
- README Workflow section: a "What you do" part listing the owner's interactions (once per
  repository, once per clone, for each piece of work, and now and then), since the agent takes the
  other steps by itself.
- This repository's own `AGENTS.md` (How to work, step 5): the same owner review before merging a
  worktree branch or archiving a change.
- Changelog line and roadmap row.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `seed-content`: the workflow fragment adds the owner review; the Superpowers fragment's finishing
  steps include it.
- `toolkit-docs`: the README Workflow section names the owner review and says what the owner does.

## Impact

- Distributed text only: `instructions/workflow.md`, `instructions/superpowers.md`. Consumers get it
  with `upgrade`; nothing to do.
- `README.md`, `AGENTS.md`, `docs/migrating.md`, `CHANGELOG.md`, `docs/roadmap.md`.
- Tests in `tests/test_seed_content.py` and `tests/test_release.py`.
- No code change.
