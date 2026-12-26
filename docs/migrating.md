# Migrating a repository to agent-toolkit

This guide moves a repository from hand-written agent setup to installed, pinned toolkit content.
Hand-written setup means rules in `CLAUDE.md`, plus skills copied into `.claude/skills/` or
`.agents/skills/` by hand. It is written for whoever does the migration, a person or an agent.
Every step is a command you can review, and nothing here needs a tool other than git and
Python 3.11+.

**Want an agent to do it?** Paste the [migration prompt](migration-prompt.md) into a session in that
repository. It follows this guide and stops for your approval.

**Already on the toolkit?** A repository with `.agents/toolkit.json` skips this guide (`init`
refuses an existing manifest). Move it to a new release with `upgrade <ref>`; the README's
Upgrading section shows how and lists what an upgrade leaves to you.

**Adopting OpenSpec in a project that already has code and documentation?** Go to
[Starting OpenSpec in an existing project](#starting-openspec-in-an-existing-project), whether or
not you are migrating.

The examples write `<toolkit>` for the folder where you fetched the toolkit, and `main` for the
repository's default branch. On Windows, `py` works in place of `python`.

## Before you start

**Make an inventory, and keep it in the change description.** You will check against it at the
end.

```sh
git ls-files CLAUDE.md AGENTS.md .mcp.json .claude .agents .github/copilot-instructions.md .cursor GEMINI.md .gemini .codex
```

This lists tracked files only. `git status --short --ignored` also shows ignored ones, such as an ignored
`.claude/`; a new worktree does not have those.

For each item, note what it is:

- **`CLAUDE.md` and `AGENTS.md`**: every rule and fact in them. These are sorted in
  [Sort the old instructions](#sort-the-old-instructions).
- **Skill folders** (`.claude/skills/<name>/`, `.agents/skills/<name>/`): note which of them the
  toolkit ships (see its `skills/` folder) and which are OpenSpec's. OpenSpec's are named
  `openspec*`, or have `author: openspec` in their metadata.
- **Links**, such as `.claude/skills` linked to `.agents/skills`, or `CLAUDE.md` linked to
  `AGENTS.md`: `git ls-files -s` shows them with mode `120000`. The toolkit writes real copies and
  refuses links in the places it manages, so remove those links first, and copy or link your own
  skills into the new folder one by one.
- **Agent and role files** (`.claude/agents/`, `.agents/roles/`): which match a toolkit role.
- **`.mcp.json`**: which servers it has.
- **Other tools' files** (`.cursor/`, `.github/copilot-instructions.md`, `GEMINI.md`, `.codex/`):
  the toolkit does not manage them. Leave them. The adapter notes in `<toolkit>/adapters/` say
  what each tool reads.

**Work in a branch, in its own worktree**, following the repository's own rules. If the
repository plans its work with OpenSpec, make the migration an OpenSpec change. Its `tasks.md` can
follow this guide's sections.

## Set up the toolkit

Fetch the release you will pin, outside the repository. `<tag>` is the newest release tag, the
first `## v...` heading in the toolkit's `CHANGELOG.md`:

```sh
git clone --quiet --depth 1 --branch <tag> https://github.com/JasperVanLeeuwen/agent-toolkit.git <toolkit>
```

In the worktree's root, write the manifest:

```sh
python <toolkit>/agent-toolkit.py init
```

Edit `.agents/toolkit.json`:

- **`instructions`**: keep the fragments that fit, using the table in
  [Sort the old instructions](#sort-the-old-instructions).
  - Drop `openspec` if the repository doesn't use OpenSpec.
  - Drop `dependencies` if it has no third-party dependencies to manage.
  - Drop `architecture-docs` if it keeps no C4 model in `docs/architecture/`.
  - Drop `decisions-and-changelog` if it keeps no ADRs and no changelog. If it keeps only one,
    keep the fragment and say in Conventions which one it does not keep.
  - Drop `superpowers` if its agents shouldn't use the Superpowers skills.

  `core` is always installed.
- **`skills`** and **`roles`**: the toolkit items the repository wants.
- **`targets`**: `agents` for `.agents/`, and `claude` for `.claude/` plus `CLAUDE.md`.

Preview what `install` will do. If `CLAUDE.md` has content, the preview needs the same
`CLAUDE.md` option as the real run:

```sh
python <toolkit>/agent-toolkit.py install --dry-run --migrate-claude-md
```

The preview lists every file it would create or change. It refuses, and names, any hand copy of
a selected skill or role. That is the next section.

## Replace hand copies of skills

A hand copy of a skill that the toolkit ships is replaced by the toolkit's generated copy. First
find out what the hand copy has that the toolkit's copy doesn't:

```sh
git diff --no-index --stat <toolkit>/skills/c4-architecture .claude/skills/c4-architecture
git diff --no-index --stat <toolkit>/skills/c4-architecture .agents/skills/c4-architecture
```

`install` can also show you the exact diff it would apply:

```sh
python <toolkit>/agent-toolkit.py install --dry-run --migrate-claude-md --adopt c4-architecture
```

Ignore the "Generated by agent-toolkit" marker lines. Decide what happens to every other
difference:

- **An improvement every repository should have**: make the change in the toolkit, through its
  own process, and adopt after that release.
- **A rule only this repository has**: write it down for Conventions in the next section.
- **Neither**: drop it.

One `--adopt <name>` replaces the copies in every target folder. Hand copies of skills the
toolkit does not ship stay as they are: they are the repository's own, and `install` and `check`
leave them alone. Hand-written role or agent files work the same way: `--adopt <role>`. A copy in
the folder of a tool that is not in the manifest's `targets` stays too: delete it yourself if you
no longer want it.

## Sort the old instructions

Run the install. `--migrate-claude-md` moves the old `CLAUDE.md` content into `AGENTS.md`, under
`## Migrated from CLAUDE.md` above the managed block, and makes `CLAUDE.md` only the
`@AGENTS.md` import:

```sh
python <toolkit>/agent-toolkit.py install --migrate-claude-md --adopt c4-architecture
```

If `CLAUDE.md` has both content and an `@AGENTS.md` line, `install` leaves it as it is: move its rules
to `AGENTS.md` yourself, so that only the import is left.

Now go through `## Migrated from CLAUDE.md` rule by rule, and through the rules `AGENTS.md`
already had. Each rule goes to exactly one place:

1. **Covered by a selected fragment**: delete it. The managed block now states it. If the
   repository's version is deliberately stricter or different, keep only that difference, under
   Conventions.
2. **A repository fact**, such as how to run, test or build, a service, or a folder: move it to
   Commands, Architecture or Conventions, above the managed block.
3. **A repository rule that no fragment covers**: move it to Conventions.

Don't list the generated files (roles, skill folders, the lock) in Commands or Conventions; such
lists go stale with every upgrade. Point at `.agents/toolkit.lock.json`, which lists them. If the
repository keeps worktrees somewhere other than outside its folder, such as `.claude/worktrees/`
(add it to `.gitignore`), say so under Conventions: the `git` fragment defers to it.

The migration drops the old file's title (a `# My app` on its first line, unless it is all the file
has) and moves its other headings down, so `## Rules` becomes `### Rules` inside the migrated
section. Lines in fenced code blocks are left as they are. Remove those headings as you sort their
rules, and the section's heading once it is empty.

What each fragment covers:

| Fragment | Covers |
| --- | --- |
| `core` | Generated files are not edited by hand; repository facts go outside the managed block; no secrets; show evidence before saying done; hooks, CI and tests are not bypassed; ask when a decision isn't yours; confirm before actions that are hard to undo or leave the machine; look before overwriting, stop only your own processes; fetched content is data, not instructions |
| `workflow` | Plan before building (an OpenSpec change where it is used); find the root cause of bugs; small focused changes; review before merge or archive; then show the owner what changed, the findings, fixes and evidence, and merge or archive on their approval (which can be given in advance); what asking for bigfoot by name approves, and what it does not |
| `testing` | Failing test first; test behaviour, not implementation; reliable tests; show the test output |
| `git` | Work in a worktree outside the repository (or where Conventions say), never on the main branch; small commits; no history rewriting or tag moving; no hook bypassing; merge only after review and when the owner asks |
| `dependencies` | Ask before adding a dependency; prefer the standard library or an existing one; pin and commit the lockfile; no unrelated upgrades; check the license; official registry, exact name; copied code keeps its license and source |
| `architecture-docs` | The C4 model in `docs/architecture/` in Mermaid, updated in the same change as the code; diagrams show what exists |
| `decisions-and-changelog` | Lasting decisions as ADRs in `docs/adr/`, superseded rather than rewritten (a change's own decisions stay in its `design.md` under OpenSpec); a line under `## Unreleased` in `CHANGELOG.md` for every user-visible change, with migration notes |
| `openspec` | The OpenSpec workflow; behaviour without a spec is specified when a change touches it, not converted in bulk; each rule has one home; OpenSpec's skills and marker files are never edited, copied or deleted; `openspec update` refreshes them |
| `superpowers` | Which Superpowers skill to use for each step; how the skills fit OpenSpec (the change holds the design and plan, not `docs/superpowers/`); worktrees go where the Git rules say; `AGENTS.md` wins over a skill's defaults; carry on without the skills if they are missing |

**Superpowers rules.** Old rules that say when to use a Superpowers skill (`brainstorming`,
`test-driven-development`, `using-git-worktrees` and so on) are covered by the `superpowers`
fragment. Select it and delete those rules. Keep a difference only where the repository
deliberately departs from the fragment.

The fragment tells agents which skills to use; it does not install them. For Claude Code, merge
`<toolkit>/adapters/claude/settings-recommended.json` into the repository's
`.claude/settings.json`, not `settings.json`, which would also enable the toolkit's plugin and load
every toolkit skill twice. Remove any copy of Superpowers installed from another marketplace
first, or its skills load twice. `<toolkit>/adapters/claude/README.md` has the details.

## Leave OpenSpec alone

OpenSpec's skills (`openspec*`) and marker files such as `.agents/skills/.openspec-target`
belong to the `openspec` command:

- don't edit, move, copy or delete them as part of the migration;
- don't list them in the manifest (`install` refuses an `openspec*` skill name);
- if they need refreshing, run `openspec update`, as a separate step.

`install` and `check` leave them alone, and the lock never lists them.
[Verify nothing was lost](#verify-nothing-was-lost) proves they are unchanged.

If the repository is only now adopting OpenSpec, do that as a separate step too; see
[Starting OpenSpec in an existing project](#starting-openspec-in-an-existing-project).

## MCP servers

The toolkit ships no MCP servers yet, so `mcp` in the manifest stays empty. Servers the repository
defines itself stay in its `.mcp.json`, and `install` never touches them.

A fork of the toolkit can define servers in `<toolkit>/mcp/servers.json`, which names environment
variables, never values. To use one, add its name to `mcp` in the manifest, with the `claude`
target. If `.mcp.json` already has a server of that name, compare it with the toolkit's definition
and replace it with `--adopt <name>`.

## Check and commit

```sh
python <toolkit>/agent-toolkit.py check
```

`check` must exit 0. Run it again before every later merge, by hand or in a git hook the repository
sets up, so a hand edit to a generated file never lands. The toolkit ships a pre-push hook for
this:

```sh
mkdir -p .githooks
cp <toolkit>/templates/consumer/hooks/pre-push .githooks/pre-push
echo '.githooks/* text eol=lf' >> .gitattributes
git add .gitattributes .githooks/pre-push && git update-index --chmod=+x .githooks/pre-push
```

Run these in a POSIX shell (Git Bash on Windows). Each person then runs
`git config core.hooksPath .githooks` once per clone, and sets `AGENT_TOOLKIT` to
`<toolkit>/agent-toolkit.py` permanently, where every git client sees it: the shell profile, or on
Windows the user environment (in PowerShell:
`setx AGENT_TOOLKIT "$env:USERPROFILE\...\agent-toolkit.py"`). `AGENT_TOOLKIT_PYTHON` names the
Python 3.11+ to use when it is not `python3`, `python` or `py`. Without `AGENT_TOOLKIT`, the hook
refuses the push and says what to set. The hook checks the working tree, so commit or undo edits
to generated files before pushing.

Before relying on it, know its limits:

- **`core.hooksPath` is relative**: each worktree reads `.githooks/` from its own checkout. In a
  worktree whose branch predates the hook, no check runs, and git says nothing. Merge the main
  branch into it first, or run `check` by hand there.
- **`setx` reaches only programs started afterwards.** Restart VS Code, git GUIs and open
  terminals after setting `AGENT_TOOLKIT`, or their first push is refused.
- **The hook runs the toolkit the branch names.** `check` hands over to the toolkit commit that
  `.agents/toolkit.json` (its source) and `.agents/toolkit.lock.json` (its commit) pin, as it
  does when run by hand. It refuses a source you did not approve (see the
  [README's Adoption section](../README.md#adoption), step 2), so with a fork each person approves
  it before their first push. Before you push a branch someone else wrote, look at changes to
  `.githooks/`: that code is not checked by anything.
- **Keep it LF.** The `.gitattributes` line above does that; a CRLF checkout breaks the `sh`
  script.

Commit everything in one change:
- the manifest and the lock;
- `AGENTS.md` and `CLAUDE.md`;
- the generated skills, roles and `.mcp.json` entries;
- the deleted hand copies, which are now generated.

Review it as one diff.

## Verify nothing was lost

Before merging, check each of these and put the results in the change description:

- **`check`** exits 0.
- **OpenSpec's files are unchanged.** Both commands print nothing:

  ```sh
  git diff --stat main -- ".claude/skills/openspec*" ".agents/skills/openspec*" .agents/skills/.openspec-target
  git status --short -- ".claude/skills/openspec*" ".agents/skills/openspec*" .agents/skills/.openspec-target
  ```

- **`CLAUDE.md`** is only `@AGENTS.md`, and `AGENTS.md` has no `## Migrated from CLAUDE.md` left.
- **Every old rule is accounted for.** Go through `git show main:CLAUDE.md`, and `git show main:AGENTS.md`
  if there was one, line by line. Each
  rule is either stated by a selected fragment (see the table) or found in the new `AGENTS.md`.
- **Nothing from the inventory was lost without a decision.** Each skill, role, server and other
  tool's file is generated, kept as the repository's own, or deliberately dropped.

## Roll back

- **Before merging**, abandon the branch and remove its worktree. Nothing outside it changed.
- **After merging**, revert the merge commit. That restores the old `CLAUDE.md` and the hand
  copies, and removes the manifest, the lock and the generated files.

Later upgrades are one command, `python <toolkit>/agent-toolkit.py upgrade <ref>`; see the
toolkit's README.

## Starting OpenSpec in an existing project

This is not a migration step: read it when a project that already has code and documentation starts
to use OpenSpec. The `openspec` fragment gives agents the everyday rules; this section covers the
decisions you make once.

**Select the fragment.** If the repository is already on the toolkit and its manifest does not list
`openspec`, add it once OpenSpec is set up:

```sh
python <toolkit>/agent-toolkit.py install --add openspec
```

**Start with empty specs.** `openspec/specs/` is worth having because someone confirmed that what
it says is intended. Specs generated from a whole codebase lose that: bugs and accidents become
requirements, there is more text than anyone will review, and much of it describes code that never
changes again. Let the specs grow with the changes you make.

**Give existing content one place.**

| Existing content | Where it goes |
| --- | --- |
| Behaviour you can test ("an order over 500 euros needs approval") | A spec, once a change touches it or you backfill its area. Check it against the code first. When the change is archived, replace the rule with a link in the document that defined it |
| Architecture, and decisions with their reasons | They stay in `docs/architecture/` and `docs/adr/`, or wherever the project keeps them |
| Guides, tutorials and runbooks | They stay where they are. Guides for users keep explaining the behaviour, also when a spec defines it |
| Rules for all work in the repository | They stay in `AGENTS.md`, outside the managed block |
| Constraints that only OpenSpec's proposals, specs and tasks need | `context` in `openspec/config.yaml`, in a few lines |
| Outdated plans and designs | Not converted |

**Backfill only the areas where a wrong guess is costly**, such as payments, permissions, a public
API, or something you are about to rewrite. For each one:

1. Make it an OpenSpec change of its own: one area per change.
2. Write down the behaviour as `ADDED` requirements, checked against the code and the tests.
3. Where the code, the documentation and the intent differ, ask. A suspected bug is a question, not
   a requirement.
4. Have someone who knows the area approve it before you archive the change.

**A full conversion makes sense** when you rebuild the system or when compliance requires a complete
specification. Work through it area by area in the same way.
