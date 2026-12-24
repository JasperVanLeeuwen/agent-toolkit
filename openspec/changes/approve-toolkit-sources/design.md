# Design

## Context

`open_toolkit()` in `agent_toolkit/source.py` fetches the source for `check`, `install` and
`upgrade`. `handover()` then runs the launcher of the pinned commit. Nothing between reading the
manifest and running that code asks whether the user wants this source.

## Goals / Non-Goals

**Goals:** a change to the manifest or the lock cannot make the toolkit fetch from, or run code from,
a source the user did not choose. The normal case needs no new step.

**Non-Goals:**
- Making it safe to work on a branch nobody trusts. Its tests, its `.agents/ready.json` and a hook
  file kept in the repository (`.githooks/pre-push`) are also its author's code.
- Choosing between versions of an approved source. A branch can still pin an older release of it.
  Only commits that the source publishes on a branch or tag can be pinned, because the cache fetches
  nothing else.

## Approaches

1. **Approved sources in the user's git configuration, with the started copy's own source approved
   from the start (chosen).** No new file, format or command, and `safe.directory` has made the
   pattern familiar. Costs one git call, and only for a source that is not approved already.
2. **Our own file and an `approve` command.** Easier to find in `--help`, but it adds a command, a
   file location for each system and a format to maintain.
3. **Allow only the started copy's own source.** The smallest, but forks started from an unchanged
   template, mirrors, SSH addresses and local folders would stop working with no way out.
4. **Never run the pinned release's code.** Removes the problem, but the result would then depend on
   the copy each person started, which the handover exists to prevent.
5. **Ask on the terminal.** Hooks and agents have no terminal to answer on.

## Decisions

- **The check sits at the start of `open_toolkit()`**, after the source is made absolute and before
  any git command. An unapproved source is not even fetched. `check` compares the manifest with the
  lock before that, and both must name the same source.
- **Comparison is exact.** URLs are compared as text: `https` and SSH addresses of one repository are
  two sources. Folders are compared as absolute, resolved paths, ignoring case on Windows. Anything
  looser is a rule an attacker can look for gaps in.
- **Only the global git configuration is read** (`git config --global --get-all`). The repository's
  own configuration is not part of a branch, but there is no reason to let it approve anything.
- **After a handover the pinned release does not ask again.** `AGENT_TOOLKIT_HANDOVER` holding the
  commit shows that the started copy already checked. Otherwise a fork whose template still names the
  original would be refused by its own release.
- **A source inside the consumer repository is refused even when approved**, unless it is the started
  copy itself. Its content changes with the branch.
- **The message is safe to copy.** It shows the approval command with the source in double quotes
  only when the source holds nothing but letters, digits, spaces and `. _ : / \ @ ~ + -`. Otherwise it
  shows the source with odd characters escaped, and the command with `<source>`. It tells an agent to
  ask the person it works for instead of approving by itself.
- **Exit code 2**, a usage error: the way forward is in the message, so no `--help` pointer.
- **A module of its own**, `agent_toolkit/approval.py`, because the rule must be easy to review.

## Risks / Trade-offs

- [An agent runs the approval command itself] → The message says not to. The git configuration is
  outside the repository, so agent tools that guard such writes will ask.
- [A team with a fork is stopped after updating] → The changelog says so first, the message gives the
  exact command, and a copy whose template names the fork needs no approval.
- [Someone approves whatever they are shown] → The message names the source and says that its code
  will run with their permissions.
- [Old copies stay open] → The changelog says to replace the copy that is started, the hook's
  `AGENT_TOOLKIT` included.

## Migration Plan

Ships in the next release with the changelog note. To undo an approval:
`git config --global --unset-all --fixed-value agent-toolkit.approvedSource <source>`.
