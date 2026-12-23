# Design

## Context

See proposal.md for the why. Today:

- The workflow rules are prose fragments (`workflow`, `testing`, `git`, `openspec`), merged into a
  consumer's `AGENTS.md` by `install` in the order the manifest lists them.
- The `seed-content` spec forbids product names in fragments, Superpowers included, and
  `tests/test_seed_content.py` enforces it with one regular expression.
- `generate` writes `adapters/claude/settings.json` with one marketplace and one enabled plugin.
- Superpowers' defaults: `brainstorming` writes `docs/superpowers/specs/<date>-<topic>-design.md`
  and hands over to `writing-plans`, which writes `docs/superpowers/plans/<date>-<name>.md`
  (unless the instructions name another place) in its own task format.
  `using-git-worktrees` prefers the tool's own worktree command; only its `git worktree add`
  fallback reads a worktree folder from the instructions. `finishing-a-development-branch`
  merges, removes the worktree and deletes the branch, and cleans up only worktrees in a folder
  the instructions declare or in its own defaults.
- The `obra/superpowers` repository is itself a Claude marketplace named `superpowers-dev`, with
  one plugin `superpowers` at its root; releases are tagged (`v7.1.0` on 2026-12-12). Superpowers
  is also in Claude's official marketplace, and has its own install route for Codex, Cursor,
  Copilot CLI, Gemini CLI and others (its README, read 2026-12-23).

## Goals / Non-Goals

**Goals:**
- An agent that has Superpowers uses the right skill at each step and ends up with OpenSpec
  artifacts, not a second set of design and plan files.
- An agent without Superpowers loses nothing: the fragment adds no rule that needs it.

**Non-Goals:**
- Blocking anything (hooks, CI gates on the workflow).
- Changing `install`, `check` or `validate` code.
- Detecting a second Superpowers copy on a person's machine.

## Decisions

1. **The fragment names Superpowers; the neutrality rule gets one exception.** The guidance only
   helps if it names the skills, and Superpowers runs in most tools the toolkit supports, so naming
   it does not tie the fragment to one agent product. Only `superpowers.md` may name it; agent
   product names stay banned everywhere. Alternative: describe the skills without the name
   ("a skill called `brainstorming`, if you have one"). Rejected: vaguer for agents, and it hides
   the real dependency from readers.

2. **The fragment does not restate rules; it maps them.** It is a short table or list: step →
   skill → what changes in an OpenSpec repository. The rules themselves stay in `workflow`,
   `testing` and `git`, so a consumer that drops `superpowers` keeps every rule. It ends with
   "where this differs, the rest of `AGENTS.md` wins" and "without these skills, carry on".

3. **Bridging OpenSpec is conditional wording, not a second fragment.** Like `workflow.md`, the
   fragment says "where this repository uses OpenSpec, ...". Alternative: an
   `openspec-superpowers` fragment. Rejected: two fragments for one idea, and consumers would have
   to know to pick both.

4. **Worktrees: the Git rules win over the tool's own command.** `using-git-worktrees` prefers a
   tool's native worktree command, which may put worktrees inside the repository; `git.md` puts
   them outside it. The fragment says to put worktrees where the Git rules say even when the tool
   has its own command, and to use `git worktree add` when that command cannot. The wording is
   conditional ("where the Git rules say") so it reads correctly when `git` is not selected.

4a. **Propose replaces `writing-plans`; archive before merge.** `brainstorming` hands over to
   `writing-plans`, whose plan file and task format differ from OpenSpec's. In an OpenSpec
   repository the propose step writes `tasks.md` and `writing-plans` is not run. Archiving is a
   commit, and the Git rules keep commits off the main branch, while
   `finishing-a-development-branch` deletes the branch when it merges, so the change is archived
   on the branch before the merge, as this repository does.

5. **Snippet: `recommended-plugins` from the upstream repository, pinned.** Each entry names a
   plugin, its marketplace, the GitHub repository and a ref, and becomes an
   `extraKnownMarketplaces` entry plus an `enabledPlugins` entry, after the toolkit's own, in the
   listed order, so output stays stable. The toolkit recommends `superpowers@superpowers-dev`
   from `obra/superpowers` at `v7.1.0`: the source is the author's repository, and a tag pins
   it the way the toolkit pins itself. The ref is required, so nothing tracks a moving branch.
   Alternatives: Claude's official marketplace (`superpowers@claude-plugins-official`) needs no
   marketplace entry but cannot be pinned; `obra/superpowers-marketplace` adds a second
   repository between the toolkit and the source and tracks the default branch. Moving the pin
   is a hand edit in `pyproject.toml` followed by `generate`.

6. **Template selects the fragment, last.** `superpowers` refers to the rules before it, so it is
   last in `templates/consumer/toolkit.json`. Existing consumer manifests are not touched; they
   opt in by adding it.

7. **Stub notes point at the Superpowers README.** One line per stub with the date read. Install
   commands are not copied, because they change and the README is the source.

## Risks / Trade-offs

- [Superpowers renames a skill or changes its default paths] → the fragment names skills and
  paths that may go stale. Mitigation: the adapter note records the date the skills were checked;
  the release checklist re-reads the Superpowers README.
- [Two copies of Superpowers] → a person who installed it from Claude's official marketplace (or
  `superpowers-marketplace`) and then enables `superpowers@superpowers-dev` loads every skill
  twice. Mitigation: the Claude notes say to remove the other copy first; the toolkit cannot see
  a person's plugins.
- [The pin goes stale] → consumers stay on `v7.1.0` until the toolkit moves it. Accepted: that
  is the point of a pin; the release checklist re-reads the Superpowers tags.
- [The marketplace is named `superpowers-dev`] → the name suggests a development channel, but it
  is the repository's own marketplace and the tag pins a release. The Claude notes say so.
- [Enabling in project settings does not install] → the snippet alone does nothing for a person
  who has not installed the plugin. Mitigation: the Claude notes say each person installs once.
- [Narrowing the product-name rule] → a later fragment could start naming tools. Mitigation: the
  test keeps the full product list for every other fragment and role brief.

## Migration Plan

None required. Consumers opt in by adding `superpowers` to `instructions` in
`.agents/toolkit.json` and running `install`; Claude users can paste the new snippet entry.
