# Design

## Context

See proposal.md for the why. What shapes the approach:

- `install` copies every file of a selected skill to `.agents/skills/` and `.claude/skills/`, adds
  the generated marker to `.py` files (after a shebang) and hashes them; `check` reports edits.
  `validate` already refuses imports outside the standard library anywhere in the tree.
- ADR 0002 and `AGENTS.md` say git is the only program the code calls.
- `.agents/toolkit.json` refuses unknown keys, and `check` hands over to the pinned toolkit version.

## Goals / Non-Goals

**Goals:** the same facts give the same result; the agent finds the script without any setup; output
short enough to paste into a review request.

**Non-Goals:** running commands in parallel, a plug-in system for checks, replacing CI or hooks. A
repository can call the script from its own hook or CI.

## Approaches

1. **Script installed with a skill (chosen by the owner).** Pinned, covered by `check`, and at a
   known path in every clone. Costs two copies when both targets are selected, and the script cannot
   share code with `agent_toolkit/`.
2. **New toolkit commands** (`agent-toolkit.py ready`). One copy, but the agent must know where the
   toolkit is on each machine, which only the optional pre-push hook makes people set.
3. **Git hooks only.** Cannot be forgotten, but runs after the tokens are spent and needs setting up
   in every clone.

## Decisions

- **ADR 0004 amends ADR 0002 for skill scripts only.** They may run git and the commands listed in
  the repository's own file. The CLI still runs only git. ADR 0002's Status gets a link to 0004;
  the rest of it stays as written. `AGENTS.md` and `openspec/config.yaml` get the same exception.
- **Configuration is a separate `.agents/ready.json`.** A new manifest key would make older toolkit
  versions refuse the manifest. Format:

  ```json
  {
    "base": "main",
    "commands": [
      {"name": "tests", "run": ["{python}", "-m", "unittest"], "timeout": 600}
    ],
    "allowSecretsIn": ["tests/test_mcp.py"]
  }
  ```

  Every key is optional. `name` and `run` are required in a command. `timeout` is in seconds and
  defaults to 600. An unknown key is an error, so a typo cannot silently drop a check.
- **FAIL is for certain facts, WARN for judgement.** A missing changelog line, an edited accepted
  ADR (a fixed link is legitimate) and work outside a linked worktree (Conventions may allow it) are
  warnings. Secrets fail although a pattern can be wrong, because a missed one costs more;
  `allowSecretsIn` is the visible way out, and each use shows in the output and in the diff.
- **Secret patterns are narrow**: known token prefixes with realistic lengths, and private key
  headers. `mcp.py`'s pattern is too loose for whole diffs (`sk-` plus one character). Entropy
  guesses are left out because of false alarms.
- **Secrets are searched per commit**, `git log -p` over base..HEAD. A merge is compared with each of
  its parents, and only lines new to all of them count, so its resolution is covered and the merged
  branch's lines are not. Git runs with fixed options (no colour, no external diff or text
  conversion, no context lines, unquoted paths), so personal settings do not change the result. NUL
  characters are dropped before matching, so UTF-16 files are covered.
- **Starting programs.** git and the commands are found by the script itself, in the absolute folders
  on PATH, and started from an argument list. That finds `npm.cmd` on Windows, which a plain list
  would not. `shutil.which` and Windows itself look in the current folder first, so a branch could
  plant a `git.exe` that a reviewer then runs. Windows runs `.cmd` files through
  its command interpreter, so special characters in their arguments may be interpreted; `SKILL.md`
  says to avoid them there. The arguments come only from the repository's file.
- **Command output goes straight to a file** in the temp folder, not through a pipe, so a leftover
  child process cannot hang the script. It is deleted when the command passes. On a time-out the
  process group is stopped on macOS and Linux; on Windows only the process itself.
- **Inherited git variables are removed** (`GIT_DIR` and the like, the list in `source.py`), for git
  and for the commands, so the script works from inside a git hook.
- **All checks run even when an early one fails**, so one run shows everything to fix.
- **The script is tested as consumers run it**: as a subprocess against temporary repositories.
- **This repository's `.agents/ready.json`** lists the unit tests, `validate --strict` and `check`,
  and allows secrets in `tests/test_mcp.py`. `tests/test_ready.py` builds its fake tokens from parts.
  Until the next release is installed here, run `python skills/ready/scripts/ready.py`.

## Risks / Trade-offs

- [Running it runs code the repository chose] → The same trust as running its tests. The README and
  `SKILL.md` say so, no shell is used, and the change gets a security review.
- [Older plans tick "owner review" as a task, which would fail the check before a review] → Such
  steps belong under "Workflow follow-up", as OpenSpec's task format says; `SKILL.md` mentions it.
- [An agent treats "Ready" as approval] → `SKILL.md` and `workflow` say it does not replace the
  review or the owner's approval.
- [Between merge and release, `init` from `main` writes a manifest that selects `ready` but pins a
  release without it, so `install` refuses] → As with earlier new roles and fragments; the
  README tells people to fetch a release tag.
- [Token savings are not measured] → The pilot repository can compare a review round before and after.

## Migration Plan

Nothing changes for a consumer until it adds `ready` to `skills`. To go back, remove it from `skills`
and run `install`; `.agents/ready.json` can stay or be deleted.
