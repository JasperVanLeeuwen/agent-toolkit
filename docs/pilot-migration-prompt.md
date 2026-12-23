# Pilot migration prompt

This is for the owner of the pilot web app. Paste the block below into a coding-agent session
opened in the pilot repository. The agent works there, under that repository's rules. This
toolkit repository never edits the pilot.

The prompt describes the pilot as it was known when the toolkit was planned. If the agent finds
something different, the prompt tells it to record the difference and ask you.

The agent stops twice for you: when its OpenSpec change is planned, and when the migration is
done and verified. It never merges or pushes.

````text
Migrate this repository's agent setup to agent-toolkit v0.2.0
(https://github.com/JasperVanLeeuwen/coding).

Ground rules
- This repository's own rules apply throughout. As they require, do the migration as an
  OpenSpec change in a git worktree of this repository. Create the worktree and the OpenSpec
  change first, before changing any file. Put the worktree where this repository's rules say.
- The toolkit's migration guide is the procedure: docs/migrating.md in the toolkit checkout.
  Make the change's tasks.md follow its sections.
- Never edit, move, copy or delete OpenSpec's files: the skills `openspec`,
  `openspec-apply-change`, `openspec-archive-change`, `openspec-explore`, `openspec-propose`,
  `openspec-sync-specs` and `openspec-update-change`, wherever they are (.claude/skills/,
  .agents/skills/), and .agents/skills/.openspec-target. Do not run `openspec update` as part of
  this change.
- When something is not covered by the guide or this prompt, do not guess. Record it in the
  change and ask me.

Steps
1. Fetch the toolkit outside this repository:
   git clone --quiet --depth 1 --branch v0.2.0 https://github.com/JasperVanLeeuwen/coding.git <toolkit>
   Read <toolkit>/docs/migrating.md and <toolkit>/README.md.
2. Take the guide's inventory and put it in the proposal. What I expect you to find:
   - All agent rules in CLAUDE.md, including rules about the Superpowers skills.
   - Hand copies of the c4-architecture skill in .claude/skills/c4-architecture and
     .agents/skills/c4-architecture.
   - The OpenSpec skills listed above, and .agents/skills/.openspec-target.
   List anything else you find as well.
3. Plan the change: proposal, design and tasks.md, following the guide. Then stop and show me the
   plan before changing anything else.
4. After I approve, in the worktree root, run:
   python <toolkit>/agent-toolkit.py init
   Keep every fragment in the manifest, `superpowers` included, plus the c4-architecture skill,
   the reviewer role and both targets, unless this repository's rules call for less. Say why for
   anything you drop.
5. Compare both hand copies of c4-architecture with <toolkit>/skills/c4-architecture
   (git diff --no-index). For each difference, record in the change whether it moves upstream,
   becomes a rule under Conventions, or is dropped. Then preview:
   python <toolkit>/agent-toolkit.py install --dry-run --migrate-claude-md --adopt c4-architecture
6. Install:
   python <toolkit>/agent-toolkit.py install --migrate-claude-md --adopt c4-architecture
   Then sort every rule under "## Migrated from CLAUDE.md" in AGENTS.md, as the guide's table
   says: delete what a fragment covers, move facts to Commands, Architecture or Conventions,
   move other rules to Conventions, and delete the empty section. The Superpowers rules are
   covered by the `superpowers` fragment: delete them, and keep only where this repository
   deliberately differs.
7. Copy <toolkit>/templates/consumer/ci/agent-toolkit.yml to .github/workflows/agent-toolkit.yml.
   Run python <toolkit>/agent-toolkit.py check and commit the migration as one change.
8. Show the evidence:
   - the output of check, with exit code 0;
   - both OpenSpec no-change commands from the guide's "Verify nothing was lost", printing
     nothing;
   - every line of the old CLAUDE.md (git show <default branch>:CLAUDE.md), each with where it
     went: which fragment covers it, or where it is in AGENTS.md;
   - the decision for each inventory item and each hand-copy difference.

Stop and wait for my approval before merging, pushing, archiving, or deleting anything that
`install` did not generate. Do not change anything outside the worktree.
````
