# Design

## Context

See proposal.md for the why. Today:

- The workflow rules are prose fragments (`workflow`, `testing`, `git`, `openspec`), merged into a
  consumer's `AGENTS.md` by `install` in the order the manifest lists them.
- The `seed-content` spec forbids product names in fragments, Superpowers included, and
  `tests/test_seed_content.py` enforces it with one regular expression.
- `generate` writes `adapters/claude/settings.json` with one marketplace and one enabled plugin.
- Superpowers' defaults: `brainstorming` writes `docs/superpowers/specs/<date>-<topic>-design.md`
  and hands over to `writing-plans`, which writes `docs/superpowers/plans/<date>-<name>.md`.
  `using-git-worktrees` first looks for a worktree folder that the instructions declare, and
  `finishing-a-development-branch` cleans up only worktrees in that folder or in its own defaults.
- Superpowers is in Claude's official marketplace (`superpowers@claude-plugins-official`) and has
  its own install route for Codex, Cursor, Copilot CLI, Gemini CLI and others (its README, read
  2026-12-23).

## Goals / Non-Goals

**Goals:**
- An agent that has Superpowers uses the right skill at each step and ends up with OpenSpec
  artifacts, not a second set of design and plan files.
- An agent without Superpowers loses nothing: the fragment adds no rule that needs it.

**Non-Goals:**
- Blocking anything (hooks, CI gates on the workflow).
- Changing `install`, `check` or `validate` code.
- Pinning a Superpowers version: the official marketplace cannot be pinned by `ref`.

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

4. **Worktrees: point at the Git rules.** `using-git-worktrees` honours a worktree folder the
   instructions declare. `git.md` already declares `../<repository>-worktrees/<branch>`, so the
   fragment says that is the declared folder, and cleanup by `finishing-a-development-branch`
   then applies to it too.

5. **Snippet: `recommended-plugins`, official marketplace only.** Claude only enables a plugin
   from a project's `enabledPlugins` without an `extraKnownMarketplaces` entry when it comes from
   `claude-plugins-official`. Accepting other marketplaces would mean also configuring their
   sources; that is not needed now, so `generate` refuses them with a clear message. The entries
   follow the toolkit's own plugin in `enabledPlugins`, in the listed order, so output stays
   stable.

6. **Template selects the fragment, last.** `superpowers` refers to the rules before it, so it is
   last in `templates/consumer/toolkit.json`. Existing consumer manifests are not touched; they
   opt in by adding it.

7. **Stub notes point at the Superpowers README.** One line per stub with the date read. Install
   commands are not copied, because they change and the README is the source.

## Risks / Trade-offs

- [Superpowers renames a skill or changes its default paths] → the fragment names skills and
  paths that may go stale. Mitigation: the adapter note records the date the skills were checked;
  the release checklist re-reads the Superpowers README.
- [The official marketplace cannot be pinned] → consumers get whatever Superpowers version is
  current. Accepted: the fragment avoids relying on version-specific behaviour beyond skill names.
- [Enabling in project settings does not install] → the snippet alone does nothing for a person
  who has not installed the plugin. Mitigation: the Claude notes say each person installs once.
- [Narrowing the product-name rule] → a later fragment could start naming tools. Mitigation: the
  test keeps the full product list for every other fragment and role brief.

## Migration Plan

None required. Consumers opt in by adding `superpowers` to `instructions` in
`.agents/toolkit.json` and running `install`; Claude users can paste the new snippet entry.
