# Using the toolkit in your repository

This is for people who work in a repository that has installed agent-toolkit. It shows what the
installed instructions have an agent do, and where you come in. To set a repository up, see the
[README's Adoption section](../README.md#adoption); to move hand-written agent rules over, see
the [migration guide](migrating.md).

You don't run the toolkit day to day. You give the agent tasks, and the instructions in
`AGENTS.md` shape how it works. The toolkit comes back only for `check` and `upgrade`.

## What install put in your repository

With the template's targets (`agents` and `claude`):

- **`AGENTS.md`**: your repository's own facts (Commands, Architecture, Conventions) at the top,
  then a managed block that holds the selected instruction fragments, such as `core`, `workflow`,
  `testing`, `git` and `openspec`. With the `claude` target, `CLAUDE.md` imports it, so Claude
  Code reads the same rules as other agents.
- **Role briefs** (`reviewer`, `plan-reviewer`, `security-reviewer`) in `.agents/roles/`
  (`agents` target) and as Claude Code subagents in `.claude/agents/` (`claude` target).
- **Skills**, such as `c4-architecture`, `ready` and `bigfoot`, in `.agents/skills/` and `.claude/skills/`.
- **MCP servers** you selected, if your toolkit defines any, as entries in `.mcp.json` (`claude`
  target). The toolkit changes only its own entries.
- **`.agents/toolkit.json`**, the manifest: what you selected, pinned to a release.
- **`.agents/toolkit.lock.json`**, the lock: the exact toolkit commit and every file it generated.

You write one more file yourself: **`.agents/ready.json`** lists the test and lint commands that the
`ready` skill runs.

Everything but the manifest, that file and your own facts is generated: don't edit it; fixes go in the
toolkit (see [Keeping the setup honest](#keeping-the-setup-honest)).

## One piece of work, start to finish

Say you want CSV export on the reports page. With the template's selection, this is what happens.
Each step names the fragment or role brief behind it.

1. **You** ask for the outcome: "add CSV export to the reports page".
2. **The agent** explores the code and asks you about anything only you can decide, such as which
   columns to export (`core`: ask when the decision is not yours). **You** answer.
3. **The agent** creates a branch in its own git worktree, outside the repository folder unless
   your Conventions name another place, and never works on the main branch (`git`).
4. **The agent** writes the plan there, before any code: what will change and why. With OpenSpec,
   that is a change with a proposal, specs and `tasks.md` (`workflow`, `openspec`). A large or
   risky plan gets a `plan-reviewer` pass first. **You** approve the plan or ask for changes. A
   small, obvious fix skips this step.
5. **The agent** builds: a failing test first, then the code, in small commits (`testing`, `git`).
   It asks **you** before adding a dependency (`dependencies`), and before anything hard to undo or
   that leaves the machine, such as a push, a delete or a publish (`core`). It updates the
   architecture diagrams when the structure changes (`architecture-docs`).
6. **The agent** records the change: a line under `## Unreleased` in `CHANGELOG.md` for anything
   users will notice, and an ADR in `docs/adr/` for a lasting decision (`decisions-and-changelog`).
7. **The agent** runs the tests and checks, with the `ready` skill's script where it is installed, and
   shows their output before saying the work is done (`core`, `testing`, `workflow`).
8. **A reviewer** following the `reviewer` brief, often a subagent, checks the work against the
   plan. When the change touches authentication, secrets, permissions or untrusted input, or adds
   shell calls or dependencies, a `security-reviewer` pass follows. **The agent** fixes the
   blocking findings (`workflow`).
9. **Owner review.** **The agent** shows **you** what the change does, the review's findings and
   what it did about each, and the test and check output. **You** approve, or ask for changes
   (`workflow`). Your approval is also the request to merge, so you are not asked twice. If you
   said "merge when the review passes" at the start, the agent goes ahead once the review passes
   and gives you the summary when it merges.
10. **The agent** archives the OpenSpec change on the branch, then merges it into the main branch
    (`git`, `workflow`). It pushes only if you ask (`core`). If your Conventions say changes go
    through pull requests, it pushes the branch and opens one instead, after asking.

With the Superpowers skills installed, the `superpowers` fragment names a skill for most steps,
such as `brainstorming`, `test-driven-development`, `requesting-code-review` and
`finishing-a-development-branch`. The steps stay the same.

### Hand it over: bigfoot

To be asked once and then left alone, start your request with the word: "bigfoot: add CSV export to
the reports page". With the `bigfoot` skill installed, the steps above change like this:

- **The agent** explores, then sends one round of questions: what it understood, its questions with a
  recommended answer each, and the approvals it expects to need, such as a new dependency. **You**
  answer once.
- It then works through steps 3 to 8 without asking. A plan review takes the place of your approval of
  the plan, and it archives the OpenSpec change on the branch after the review.
- **You** get one summary that starts with "Ready to merge" or "Not ready". It lists each decision
  the agent made for you, with the reason and the alternative, the review's findings and the check
  output. Overrule what you like; the agent never merges until you say so.

These still wait for you: a push, a publish, a delete git cannot undo, and a new dependency you did
not approve. The agent finishes what it can and reports the rest. A real secret in the repository ends
the run at once. If you name an issue or a file that describes the work, it always waits for your reply.

Your tool's own permission prompts still appear. To walk away, allow only the commands the run needs,
such as your tests and local git commands, and keep a prompt on pushes and deletes. Don't turn the prompts
off: they are the only real lock on an agent that nobody is watching.

An agent should start bigfoot only when you ask for it by name. That is an instruction, not a technical
lock.

### Scan for secrets and vulnerable dependencies

The `security-scan` skill tells agents how to use open source scanners. It is not selected by default: add
it to `skills` in the manifest and run `install`. The toolkit does not install scanners; you do. If
you have none, the skill recommends two, and each works without the other:

- [Betterleaks](https://github.com/betterleaks/betterleaks) finds leaked secrets, and is useful in any repository.
- [OSV-Scanner](https://google.github.io/osv-scanner/) finds vulnerable dependencies, and is useful where there are
  dependency files.

Then ask for a scan, or let the agent run one when a branch changes a dependency file.

- **A leaked secret** stops the work, however old it is. The agent tells **you** where it is, and that it
  must be revoked.
- **A vulnerable dependency** that the branch adds is fixed before the review. One that was already there is
  reported to **you** and does not block the review.
- **A false positive** is explained. The agent never silences a finding without your approval.

## Keeping the setup honest

- **`check`** regenerates everything from the locked toolkit commit and fails when a generated
  file, the managed block, the `CLAUDE.md` import, a toolkit `.mcp.json` entry or the lock
  differs. If your repository has the pre-push hook, it runs `check` on every push; otherwise run
  it before merging (see the [README's Adoption section](../README.md#adoption), step 5).
- **`check` fails because a generated file was edited.** Undo the edit. If it was a real fix, make
  it in the toolkit, release it, and upgrade.
- **`check` names links.** The toolkit does not work through links in the places it manages. If
  the link is yours, such as `.claude/skills` linked to `.agents/skills`, remove the link (not
  what it leads to) and run `install`, which writes real copies of the toolkit's skills. Then copy
  or link your own into the new folder one by one, and run `openspec update` for OpenSpec's. If
  you did not expect it, look at who added it.
- **`check` says the toolkit source is not approved.** The manifest names a toolkit other than the
  one your copy came from. If your team uses a fork, approve it with the command shown. If you did
  not expect it, look at who changed `.agents/toolkit.json` before you approve anything.

For a rule only your repository needs, or an item you don't want, see "When something needs to
change" in the [README's Workflow section](../README.md#workflow).

## Taking a new release

Run (or ask the agent for) `upgrade <ref>`, after a `--dry-run`. In a terminal it asks which new
items you want, such as a skill that this release added. An agent that upgrades cannot answer that: it
gets a list, reads the items, tells you what each one does and needs, asks you which ones to add, and
runs the command again with `--add <name>`. Then do what the
[README's Upgrading section](../README.md#upgrading) leaves to you, review the result and commit
it as one change.
