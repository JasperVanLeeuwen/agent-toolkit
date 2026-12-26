# Migration prompt

This is for the owner of a repository with hand-written agent setup, such as rules in `CLAUDE.md` or skills
copied in by hand. Paste the block below into a coding-agent session opened in that repository. The agent
moves it to agent-toolkit with the [migration guide](migrating.md), under the repository's own rules.

- **No agent setup yet?** Follow the [README's Adoption section](../README.md#adoption) instead.
- **Already on the toolkit?** Move to a new release with `upgrade <ref>`; see the
  [README's Upgrading section](../README.md#upgrading).

The agent stops twice for you: when the plan and its questions are ready, and when the migration is done and verified. It never
merges or pushes. If you know something it should not have to find out, such as rules you want to drop, add
it below the block.

````text
Migrate this repository's agent setup to agent-toolkit v0.10.0
(https://github.com/JasperVanLeeuwen/agent-toolkit).

Ground rules
- If this repository already has `.agents/toolkit.json`, stop and tell me: it is on the toolkit, and
  `upgrade <ref>` moves it to a new release.
- This repository's own rules apply throughout. Work on a branch in a git worktree of this repository, placed
  where its rules say, or else outside the repository folder. Create it before changing any file.
- The toolkit's migration guide is the procedure: docs/migrating.md in the toolkit checkout. This prompt adds
  the order, the stops and the evidence.
- If this repository uses OpenSpec (it has an openspec/ folder), plan the migration as an OpenSpec change
  whose tasks.md follows the guide's sections. Otherwise, write the same things in a written plan, for the
  change description and not as a file in the repository; do not set up OpenSpec. "The plan" below means
  either one.
- Never edit, move, copy or delete OpenSpec's files, wherever they are (.claude/skills/, .agents/skills/):
  the skills named `openspec*` or with `author: openspec` in their metadata, and
  .agents/skills/.openspec-target. Do not run `openspec update` as part of this change.
- When something is not covered by the guide or this prompt, do not guess. Record it in the plan and ask me.

Steps
1. Fetch the toolkit outside this repository:
   git clone --quiet --depth 1 --branch v0.10.0 https://github.com/JasperVanLeeuwen/agent-toolkit.git <toolkit>
   Read <toolkit>/docs/migrating.md and <toolkit>/README.md.
2. Take the guide's inventory and put it in the plan. For each item, say what will happen to it:
   - Rules and facts in CLAUDE.md and AGENTS.md, including rules about the Superpowers skills.
   - Hand copies of skills and roles. Those you select in step 3 are replaced by the toolkit's copy: compare
     every hand copy with it (git diff --no-index), and record for each difference whether it moves upstream,
     becomes a rule under Conventions, or is dropped. Those the toolkit does not ship, and those you do not
     select, stay as they are.
   - Symbolic links in the places the toolkit manages: the toolkit refuses them, so say what replaces each. If a
     link made OpenSpec's skills visible in a second folder, they are gone from there once the link is removed:
     say so in the plan, and tell me at the end to run `openspec update` as a separate step.
   - OpenSpec's files and other tools' files, which stay as they are.
3. Choose what to install: which instruction fragments, skills, roles and targets fit this repository, using
   the guide's list of when to drop a fragment. Say why for anything you leave out. The manifest that `init`
   writes is <toolkit>/templates/consumer/toolkit.json. It does not select everything the toolkit ships: read
   what it leaves out, and put in the plan what each item does and needs.
4. Finish the plan with your questions: ask me which of those items to add, and whether I want the pre-push hook
   from the guide's "Check and commit". Then stop and show it to me before changing anything else.
5. After I approve, replace the links as planned (`init` refuses some of them), then run in the worktree root:
   python <toolkit>/agent-toolkit.py init
   Edit .agents/toolkit.json to the approved selection. Then preview:
   python <toolkit>/agent-toolkit.py install --dry-run
   Add --migrate-claude-md if CLAUDE.md has content and no `@AGENTS.md` line. If it has both content and an
   `@AGENTS.md` line, `install` leaves it alone: move its rules to AGENTS.md yourself in step 6, so that only the
   import is left. Add one --adopt <name> for each hand copy that the plan replaces. If the preview refuses or
   lists something the plan does not cover, ask me.
6. Run the same command without --dry-run. Then sort every rule under "## Migrated from CLAUDE.md" in
   AGENTS.md, and the rules AGENTS.md already had, as the guide says: delete what a selected fragment covers,
   move facts to Commands, Architecture or Conventions, move other rules to Conventions, and delete the empty
   section. If the `superpowers` fragment is selected, it covers the Superpowers rules: keep only where this
   repository deliberately differs.
7. If the `ready` skill is selected, list this repository's own test and lint commands in .agents/ready.json.
   Take them from its instructions; do not invent them.
8. Add the pre-push hook if I asked for it. Run python <toolkit>/agent-toolkit.py check and commit the migration
   as one change. Do not add a CI workflow file.
9. Show the evidence:
   - the output of check, with exit code 0, and of this repository's own tests;
   - if it has OpenSpec's files, both no-change commands from the guide's "Verify nothing was lost", printing
     nothing;
   - every rule of the old CLAUDE.md and AGENTS.md (git show <default branch>:<file>), each with where it went:
     which fragment covers it, or where it is in AGENTS.md;
   - the decision for each inventory item and each hand-copy difference.

Stop and wait for my approval before merging, pushing, archiving, or deleting anything that `install` did not
generate, except what the approved plan replaces. Do not change anything outside the worktree and
<toolkit>; the toolkit keeps its own cache in your user folder.
````
