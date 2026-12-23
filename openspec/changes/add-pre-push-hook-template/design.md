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

## Risks / Trade-offs

- [Developers without the toolkit can't push] → The message says exactly what to set.
  `git push --no-verify` remains possible, but the rules forbid it.
