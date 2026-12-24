# Using the toolkit in your repository

This is for people who work in a repository that has installed agent-toolkit. It shows what the
installed instructions have an agent do, and where you come in. To set a repository up, see the
[README's Adoption section](../README.md#adoption); to move hand-written agent rules over, see
the [migration guide](migrating.md).

You don't run the toolkit day to day. You give the agent tasks, and the instructions in
`AGENTS.md` shape how it works. The toolkit comes back only for `check` and `upgrade`.

## What install put in your repository

- **`AGENTS.md`**: your repository's own facts (Commands, Architecture, Conventions) at the top,
  then a managed block that holds the selected instruction fragments, such as `core`, `workflow`,
  `testing`, `git` and `openspec`. `CLAUDE.md` imports it, so Claude Code reads the same rules as
  other agents.
- **Role briefs** (`reviewer`, `plan-reviewer`, `security-reviewer`) in `.agents/roles/`, and, with
  the `claude` target, as Claude Code subagents in `.claude/agents/`.
- **Skills**, such as `c4-architecture`, in `.agents/skills/` and, with the `claude` target,
  `.claude/skills/`.
- **MCP servers** you selected, as entries in `.mcp.json`. The toolkit changes only its own
  entries.
- **`.agents/toolkit.json`**, the manifest: what you selected, pinned to a release.
- **`.agents/toolkit.lock.json`**, the lock: the exact toolkit commit and every file it generated.

The managed block, the role briefs, the skills and the lock are generated: change them in the
toolkit, never in your copy (see [Keeping the setup honest](#keeping-the-setup-honest)).

## One piece of work, start to finish

Say you want CSV export on the reports page. With the template's selection, this is what happens.
Each step names the fragment or role brief behind it.

1. **You** ask for the outcome: "add CSV export to the reports page".
2. **The agent** explores the code and asks you about anything only you can decide, such as which
   columns to export (`core`: ask when the decision is not yours). **You** answer.
3. **The agent** writes the plan before any code: what will change and why. With OpenSpec, that is
   a change with a proposal, specs and `tasks.md` (`workflow`, `openspec`). A large or risky plan
   gets a `plan-reviewer` pass first. **You** approve the plan or ask for changes. A small, obvious
   fix skips this step.
4. **The agent** creates a branch in its own git worktree, outside the repository folder unless
   your Conventions name another place, and never works on the main branch (`git`).
5. **The agent** builds: a failing test first, then the code, in small commits (`testing`, `git`).
   It asks **you** before adding a dependency (`dependencies`), and before anything hard to undo or
   that leaves the machine, such as a push, a delete or a publish (`core`). It updates the
   architecture diagrams when the structure changes (`architecture-docs`).
6. **The agent** records the change: a line under `## Unreleased` in `CHANGELOG.md` for anything
   users will notice, and an ADR in `docs/adr/` for a lasting decision (`decisions-and-changelog`).
7. **The agent** runs the tests and checks and shows their output before saying the work is done
   (`core`, `testing`).
8. **A reviewer**, usually a subagent following the `reviewer` brief, checks the work against the
   plan. When the change touches authentication, secrets, permissions or untrusted input, or adds
   shell calls or dependencies, a `security-reviewer` pass follows. **The agent** fixes the
   blocking findings (`workflow`).
9. **Owner review.** **The agent** shows **you** what the change does, the review's findings and
   what it did about each, and the test and check output. **You** approve, or ask for changes
   (`workflow`). Your approval is also the request to merge, so you are not asked twice. If you
   said "merge when the review passes" at the start, the agent goes ahead once the review passes
   and gives you the summary when it merges.
10. **The agent** archives the OpenSpec change on the branch, then merges it into the main branch
    (`git`, `workflow`). Where your repository merges through pull requests, it pushes the branch
    and opens a pull request instead; it asks before pushing.

With the Superpowers skills installed, the `superpowers` fragment names a skill for most steps,
such as `brainstorming`, `test-driven-development`, `requesting-code-review` and
`finishing-a-development-branch`. The steps stay the same.

## Keeping the setup honest

- **`check`** compares the generated files, the managed block and `.mcp.json` with the lock, and
  fails on any difference. If your repository has the pre-push hook, it runs `check` on every push;
  otherwise run it before merging (see the [README's Adoption section](../README.md#adoption),
  step 5).
- **`check` fails because a generated file was edited.** Undo the edit. If the edit was a real fix,
  make it in the toolkit, release it, and upgrade.
- **A rule only your repository needs** goes in your `AGENTS.md`, outside the managed block. Where
  it is more specific than a toolkit rule, agents follow it.
- **A fragment, skill, role or MCP server you don't want** comes out of the manifest. The next
  `install` removes its generated copy.

## Taking a new release

1. Run (or ask the agent for) `upgrade <ref>`, after a `--dry-run`. It sets `ref` in the manifest
   and reinstalls from it.
2. Read the [changelog](../CHANGELOG.md) entries between the two releases for migration notes.
3. Do what an upgrade leaves to you: select any new fragments, skills or roles you want, copy the
   pre-push hook again if it changed, and paste the new Claude settings snippet if you use one.
4. Review the result and commit it as one change, so the review shows exactly what the upgrade
   does (see the [README's Upgrading section](../README.md#upgrading)).
