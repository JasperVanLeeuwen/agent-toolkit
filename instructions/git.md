## Git

- **Work in a git worktree, never on the main branch.** Start each piece of work on its own
  branch in its own worktree, placed outside the repository folder (for example
  `../<repository>-worktrees/<branch>`), so parallel work and the main checkout stay apart. If
  this repository's Conventions name another place, such as a git-ignored folder an agent tool
  creates, use that.
- **Commit in small steps that each make sense.** The message says what changed and why.
  Do not commit generated build output, local settings or secrets.
- **Do not rewrite shared history.** No force-pushing shared branches and no moving release tags.
- **Do not bypass hooks.** Never commit with `--no-verify` or skip signing; fix what the hook found.
- **Merge only after review**, and only when the person who owns the branch asks for it.
