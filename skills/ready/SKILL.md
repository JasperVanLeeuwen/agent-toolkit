---
name: ready
description: Checks with one script that a change is ready for review (branch, clean tree, OpenSpec tasks, changelog, ADRs, secrets, tests). Use when a change seems finished, before asking for a review, and when reviewing one.
---

# Ready for review?

Run the script in this skill's folder from anywhere in the repository, instead of checking these
things one by one. It needs Python 3.11 or later and git, nothing else:

```sh
python <this skill's folder>/scripts/ready.py
```

On Windows, `py` works in place of `python`. `--base <branch>` compares with another branch than the
one it finds (`base` in the configuration, the remote's default branch, `main` or `master`).

## Read the result

One line per check, then a verdict. Exit code 0 means ready, 1 a failed check, 2 a usage or
configuration error, 3 that it cannot run here.

- **FAIL**: a fact that must change before a review. Fix it, commit, and run the script again.
- **WARN**: you decide. Say in your report why it is fine, or fix it.
- **SKIP**: the check does not apply, with the reason.

| Check | Fails when | Warns when |
| --- | --- | --- |
| branch | you are on the base branch | HEAD is detached, there are no commits, or it is not a linked worktree |
| clean tree | something is uncommitted | |
| tasks | a `tasks.md` this branch touches has an open task | a change has no `tasks.md`, or no tasks in it |
| changelog | | no line was added under `## Unreleased` |
| adr | two records have the same number | an accepted record was edited or deleted |
| secrets | a commit on the branch adds something shaped like a token or private key | |
| your commands | one fails, cannot start or runs out of time | none are configured, or they change the tree |

The secrets check reads what commits add to files, not commit messages or file names. A failing
command's full output stays in a file in the temp folder, whose path is shown; delete it if it holds
anything private.

Put the output in your review request: it is the evidence. "Ready" means a review can start. It does
not judge the code or the tests, and it does not replace the review or the owner's approval.

- **A secret was found.** It is in the branch's history even if a later commit removed it. Stop and
  tell the person you work for: a real one must be revoked. Never add a file to `allowSecretsIn` to
  get past a real secret.
- **"Owner review" is an open task.** Steps that come after this check belong in `tasks.md` as plain
  bullets under `## Workflow follow-up`, not as checkboxes.

## Configure it

`.agents/ready.json` belongs to the repository. Without it, the script says that the tests were not
run. Take the commands from the repository's own instructions; don't invent them.

```json
{
  "base": "main",
  "commands": [
    {"name": "tests", "run": ["{python}", "-m", "unittest"], "timeout": 900},
    {"name": "lint", "run": ["npm", "run", "lint"]}
  ],
  "allowSecretsIn": ["tests/fixtures/fake-tokens.txt"]
}
```

- Every key is optional. In a command, `name` and `run` are required. `timeout` is in seconds
  (default 600).
- `run` is the program and its arguments, one string each. There is no shell, so `&&`, `*` and `$X`
  mean nothing; list two commands instead. `{python}` is the Python that runs the script.
- Commands run in order from the repository's root, with your permissions. Review a change to this
  file like code.
- On Windows, programs such as `npm` are `.cmd` files, which Windows runs through its command
  interpreter. Keep characters such as `&`, `|` and `%` out of their arguments.
- When a command runs out of time on Windows, only that program is stopped. Programs it started, such
  as what `npm` runs, can go on in the background.
- `allowSecretsIn` lists exact paths of files that hold fake tokens on purpose.
