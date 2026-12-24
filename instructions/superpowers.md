## Superpowers

When the Superpowers skills (https://github.com/obra/superpowers) are available, use them to
follow the rules in this file. They are a way of following those rules, not extra rules: where a
skill's default differs from anything else in this `AGENTS.md`, `AGENTS.md` wins.

| Step | Skill |
| --- | --- |
| Work out what is wanted, choose an approach, agree on a design | `brainstorming` |
| Turn the agreed design into a plan | `writing-plans` |
| Carry out the plan | `executing-plans`, or `subagent-driven-development` to hand tasks to subagents |
| Write a failing test first | `test-driven-development` |
| Find a bug's root cause before fixing it | `systematic-debugging` |
| Show the evidence before saying work is done | `verification-before-completion` |
| Get a review, and act on its findings | `requesting-code-review`, `receiving-code-review` |
| Start work in its own worktree | `using-git-worktrees` |
| Finish a branch | `finishing-a-development-branch` |

- **Where this repository uses OpenSpec, the OpenSpec change holds the design and the plan.**
  - Once the design from `brainstorming` is agreed, OpenSpec's propose step takes the place of
    `writing-plans`: it writes the change (proposal, specs and `design.md`) and its `tasks.md`,
    which is the plan, in OpenSpec's task format. Do not also run `writing-plans`, and save no
    design or plan file under `docs/superpowers/`.
  - Carry the plan out with `executing-plans` or `subagent-driven-development`, ticking each task
    in `tasks.md` when it is done.
  - Finishing a branch means: review, fix the blocking findings, show the owner and wait for
    their approval (see the workflow rules), archive the change on the branch, then merge.
- **Worktrees go where the Git rules say.** Where the Git rules say where worktrees go, put them
  there, even when your tool has its own worktree command: if that command cannot create the
  worktree there, use `git worktree add`. Clean up only worktrees in that place.
- **If these skills are not available, follow the rules in this file as written.** Do not stop,
  and do not ask the person to install anything.
