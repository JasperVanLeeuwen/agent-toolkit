# Spec Delta

## ADDED Requirements

### Requirement: Git calls ignore an inherited repository
The toolkit's git calls SHALL NOT be steered by environment variables that point git at a
repository (such as `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and `GIT_COMMON_DIR`), so a
command started from a git hook works on the cache and the folders it names, never on the
repository that ran the hook.

#### Scenario: Run from a hook in a linked worktree
- **WHEN** `check` runs with `GIT_DIR` set to the consumer's worktree git folder
- **THEN** it fetches and resolves refs in the toolkit cache and leaves the consumer's refs
  unchanged
