# Design

## Context

Every git call goes through `git()` in `agent_toolkit/source.py`. The only other program the CLI
starts is Python itself, by its full path, for the handover.

## Goals / Non-Goals

**Goals:** no git comes from the current folder or a relative folder on PATH, whichever release is
pinned.

**Non-Goals:** protecting against a PATH that names an unsafe absolute folder, such as an activated
`.venv/Scripts` inside the repository; making `check` safe on a branch nobody trusts; changing
`ready.py`.

## Approaches

1. **Full path from PATH, plus the Windows option for the handover (chosen).** Holds without relying
   on a Windows setting for our own calls, and covers pinned releases already published.
2. **Only set `NoDefaultCurrentDirectoryInExePath` at start-up.** One line, but it changes the
   process's environment for everything, and does not cover relative folders on PATH.
3. **`shutil.which("git")`.** It looks in the current folder first on Windows, which is the problem.

## Decisions

- On Windows only `git.exe` is looked for, as today. Accepting `git.cmd` would run it through the
  command interpreter, where characters in a ref could be interpreted.
- The PATH without empty and relative folders goes to git and to the handover child on every system:
  the option above does not cover those folders, and other systems search them too.
- The option is added only to the handover child's environment, and only on Windows. Its name is
  written in capitals: Windows ignores case, and `os.environ` holds capitals, so a value the user
  already set is replaced instead of duplicated.
- The lookup is not shared with `skills/ready/scripts/ready.py`: that script is one file that runs
  in a consumer without the toolkit.

## Risks / Trade-offs

- [git reachable only through a relative PATH folder is no longer found] → The message says that only
  absolute folders on PATH are searched.
- [A user starts an old toolkit copy directly] → The changelog tells them to fetch the new release,
  or to set `NoDefaultCurrentDirectoryInExePath=1`.
