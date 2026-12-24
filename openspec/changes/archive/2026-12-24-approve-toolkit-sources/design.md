# Design

## Context

`open_toolkit()` in `agent_toolkit/source.py` fetches the source for `check`, `install` and
`upgrade`. `handover()` then runs the launcher of the pinned commit. Nothing between reading the
manifest and running that code asks whether the user wants this source.

Approving a name is not enough: what git reads for that name must be what the user meant. Today
`git clone` runs in the consumer repository and tries the source as a folder first, any cache folder
is trusted, and cloning a local folder copies every commit in it.

## Goals / Non-Goals

**Goals:** a change to files in the repository cannot make the toolkit fetch from, or run code from,
a source the user did not choose. The normal case needs no new step.

**Non-Goals:**
- Making it safe to work on a branch nobody trusts. Its tests, its `.agents/ready.json` and a hook
  file kept in the repository (`.githooks/pre-push`) are also its author's code.
- Choosing between versions of an approved source. A branch can pin any commit on any branch or tag
  of it, an old release or a local branch included. Approving a folder covers whatever it later holds.
- Cleaning caches that were filled before this change.

## Approaches

1. **Approved sources in the user's git configuration, with the started copy's template source
   approved from the start (chosen).** No new file, format or command, and `safe.directory` has made
   the pattern familiar. Costs one git call, and only for a source that is not approved already.
2. **Our own file and an `approve` command.** Easier to find in `--help`, but it adds a command, a
   file location for each system and a format to maintain.
3. **Allow only the started copy's own source.** The smallest, but forks started from an unchanged
   template, mirrors, SSH addresses and local folders would stop working with no way out.
4. **Never run the pinned release's code.** Removes the problem, but the result would then depend on
   the copy each person started, which the handover exists to prevent.
5. **Ask on the terminal.** Hooks and agents have no terminal to answer on.

## Decisions

**Which sources**

- **The check sits at the start of `open_toolkit()`**, before any git command receives the source.
  `check` compares the manifest with the lock before that, and both must name the same source.
- **Comparison is exact.** Addresses are compared as text: `https` and SSH addresses of one
  repository are two sources. Folders are compared as absolute, resolved paths, ignoring case on
  Windows. An approved value that is a relative path never matches, or it would mean another folder
  in every repository; the message prints the absolute path.
- **Network paths are text too.** A source that starts with two slashes or backslashes is compared
  without resolving it, because resolving it already contacts the host.
- **"Inside the repository"** means below the nearest parent folder that holds `.git`, or below the
  current folder when there is none. It is tested on the path as written, before links are
  followed and one folder at a time, and again on the resolved path. Git also tries `<folder>.git`,
  so that name is tested too. `..` after a folder name is refused: past a
  link it means another folder than it seems to. `file://` is refused, so that it is no way around this.
- **The started copy's folder gets no automatic approval.** It would let a manifest that guesses
  `../agent-toolkit` pin any branch of the user's clone. Maintainers approve their clone once.
- **Without a readable template, no source is approved automatically.** Such a copy (`pipx`, `uvx`)
  asks for approval of the official source as well.
- **Only the global git configuration is read** (`git config --global --includes --get-all`), with
  the process environment that `git()` uses. Any git error counts as not approved.

**What is fetched**

- **Clone and fetch run in the cache folder**, whose path is made absolute first, so an address
  cannot match a folder in the repository. This covers `vendor` too.
- **A cache inside the repository is refused** with exit code 2, by the same definition of inside.
- **Local folders are cloned with `--no-local`**, and `open_toolkit()` requires a branch or tag of the
  cached repository to contain the commit, because existing caches already hold more. A pinned
  commit that a force-push removed is then refused even when it is still cached.

**After a handover**

- **The pinned release does not ask again**, or a fork whose template still names the original would
  be refused by its own release. It skips the question only when the running code is itself the
  snapshot `<cache>/snapshots/<AGENT_TOOLKIT_HANDOVER>`, marker file included. The variable alone
  proves nothing: it could be left over in someone's shell.
- **It never hands over again.** If it finds another commit than the variable names, it stops.
- **A manifest or lock behind a link in the repository is refused** before it is opened. The link could
  lead to a network host, or to storage that names another source on the second read.

**The message**

- It tells an agent to ask the person it works for, and only then shows the source, in quotes, on its
  own line and at most 300 characters long, because the source can hold sentences meant for an agent.
- The approval command holds the source only when that has nothing but ASCII letters, digits and
  `. _ : / \ @ ~ + -`, and no backslashes that Git Bash would change. Spaces are allowed only in a
  folder that exists, which a branch cannot create outside the repository. Otherwise the source is
  shown escaped and the command has `<source>`.
- A manifest or lock with control or invisible characters is refused, since other messages repeat it.
  Errors and `check` problems escape them as well.
- **Exit code 2**, a usage error: the way forward is in the message, so no `--help` pointer.

**A module of its own**, `agent_toolkit/approval.py`, because the rule must be easy to review.

## Risks / Trade-offs

- [An agent runs the approval command itself] → The message says not to. The git configuration is
  outside the repository, so agent tools that guard such writes will ask.
- [A team with a fork, or CI with its cache in the checkout, is stopped after updating] → The
  changelog says so first, and each message says what to do.
- [Someone approves whatever they are shown] → The message names the source and says that its code
  will run with their permissions.
- [Someone keeps their home folder in git and runs the toolkit below it, outside any other
  repository] → The default cache then counts as inside and is refused. Rare; the message names both
  folders, and `git init` in the project or another cache folder solves it.
- [Old copies stay open] → The changelog says to replace the copy that is started, the hook's
  `AGENT_TOOLKIT` included, and how to empty the cache.

## Migration Plan

Ships in the next release with the changelog note. To undo an approval:
`git config --global --unset-all --fixed-value agent-toolkit.approvedSource <source>`.
