# Design

## Decisions

1. **`pre-push`, not `pre-commit`.** `check` resolves the pinned ref, which may fetch from the
   source, so it is too slow to run on every commit. The README already names `pre-push`.
2. **POSIX `sh`.** Git for Windows runs hooks with its bundled `sh`, so one script works on all
   three systems. Alternative: a Python hook. Rejected: the shebang would have to name an
   interpreter, which differs across systems.
3. **The launcher comes from `AGENT_TOOLKIT`.** Consumers keep the toolkit wherever they cloned
   it, so the path can't be committed into the repository. Any copy works, because `check` hands
   over to the locked commit. The hook fails closed when the variable is unset: a hook that
   silently skips is a rule that doesn't hold (`core`).
4. **Python detection runs each candidate** with a 3.11 version test, not just `command -v`. On
   Windows, `python3` can be a store stub that exists but does not run.
5. **The test goes through git.** The test pushes to a local bare remote with `core.hooksPath`
   set, and sets `AGENT_TOOLKIT_PYTHON` to the interpreter running the tests. That way it only
   calls `git` and never touches the network.

6. **The toolkit's git calls drop the repository variables** (`git rev-parse --local-env-vars`,
   plus `GIT_NAMESPACE`). Git exports `GIT_DIR` to hooks in a linked worktree; without this,
   `check` ran from the hook fetched into the consumer's own repository (found in review). The
   list is fixed in code rather than asked from git on every call. Config variables such as
   `GIT_CONFIG_PARAMETERS` are kept, so a person's `-c` settings (a proxy, say) still apply.
7. **A set `AGENT_TOOLKIT_PYTHON` must work.** When it is set but not a Python 3.11+, the hook
   fails rather than falling back, so a typo is not hidden.

## Risks / Trade-offs

- [The "no Python 3.11+ on PATH" branch has no test: on Linux git and `python3` share
  `/usr/bin`, so a test cannot hide one without the other] → It is a three-line message; the
  named-Python branch is tested.

- [Developers without the toolkit can't push] → The message says exactly what to set.
  `git push --no-verify` remains possible, but the rules forbid it.
