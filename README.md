<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg" />
  <img src="docs/assets/logo-light.svg" alt="agent-toolkit logo: a toolbox with a face that winks with a check mark" width="420" />
</picture>

# agent-toolkit

One place for the coding-agent setup that several repositories share: working instructions,
skills (Agent Skills format), role briefs and MCP server definitions. It comes with a small
Python tool that installs them into a consumer repository and reports when the installed copies
drift.

Requires Python 3.11 or later and git. Nothing else to install. MIT licensed.

## Principle

- **Content lives once, here, in tool-neutral formats.** Each agent tool gets a thin adapter that
  points at the content or is generated from it. ([ADR 0001](docs/adr/0001-neutral-core-with-thin-adapters.md))
- **Consumers hold generated copies only.**
  - `install` writes every toolkit file in a consumer repository from a pinned release, marks it
    as generated, and records its hash in a lock file.
  - `check` fails when any of them differs; run it before every merge.
  - A fix is made here, never in the copy.
- **Consumers pin a release tag.** Upgrading is an explicit change you review: `upgrade <ref>`.
  Release tags never move.
- **Rules that must hold are enforced outside the agent**, by `check`, `validate` and tests, not by
  asking the agent nicely.
- **Each consumer owns its facts.** Commands, architecture and conventions live in its own
  `AGENTS.md`, outside the block the toolkit manages.
- **Standard library only.** `python agent-toolkit.py` runs from a checkout on Windows, macOS and
  Linux, with no packages. ([ADR 0002](docs/adr/0002-python-standard-library-only.md))
- **OpenSpec's own skills are never touched.** ([ADR 0003](docs/adr/0003-openspec-skills-stay-out.md))

## Layout

```
agent-toolkit.py    launcher: checks the Python version, then runs agent_toolkit.cli
agent_toolkit/      init, install, upgrade, check, validate, vendor, generate
instructions/       AGENTS.md fragments; core.md is always installed
skills/             skills in the Agent Skills format (skills/<name>/SKILL.md)
roles/              role briefs (roles/<name>.md): reviewer, plan-reviewer, security-reviewer
mcp/                servers.json: neutral MCP server definitions (format in mcp/README.md)
vendor/             vendor.json: where third-party content came from, and its license
adapters/           per-tool notes (adapters/<tool>/README.md) and generated Claude files
templates/consumer/ AGENTS.md, toolkit.json and the pre-push hook for consumer repos
docs/               guides (migrating, using the toolkit), a migration prompt, ADRs, the C4 model, roadmap
tests/              unittest suite (python -m unittest)
.claude-plugin/     generated: makes this repository a Claude plugin marketplace
```

In a consumer repository, after `install`:

```
.agents/toolkit.json        the manifest: source, pinned ref, what to install (yours to edit)
.agents/toolkit.lock.json   the lock: the commit and a hash of every generated file (generated)
.agents/ready.json          your test and lint commands for the ready skill (yours, optional)
AGENTS.md                   your facts, then the managed block between agent-toolkit markers
CLAUDE.md                   imports @AGENTS.md (target "claude")
.agents/skills/, .agents/roles/       target "agents"
.claude/skills/, .claude/agents/      target "claude"
.mcp.json                   only the selected servers' entries are managed (target "claude")
```

## Adoption

These steps set up a repository with no agent setup yet. A repository that already has hand-written
rules in `CLAUDE.md` or hand copies of skills is moved with [docs/migrating.md](docs/migrating.md)
instead. To have an agent do it, paste the [migration prompt](docs/migration-prompt.md) into a session there.
The guide also covers
[starting OpenSpec in an existing project](docs/migrating.md#starting-openspec-in-an-existing-project).

1. **Fetch the toolkit at the release you want.** Put it anywhere outside your repository. This
   copy only runs the commands; `install` fetches the pinned ref into its own cache.

   ```sh
   git clone --quiet --depth 1 --branch v0.10.0 https://github.com/JasperVanLeeuwen/agent-toolkit.git ~/agent-toolkit-v0.10.0
   ```

   The examples below write `python ~/agent-toolkit-v0.10.0/agent-toolkit.py`. On Windows,
   `py` works in place of `python`. In Windows PowerShell, write `$HOME` instead of `~`.

2. **Write the manifest**, in the root of your repository:

   ```sh
   python ~/agent-toolkit-v0.10.0/agent-toolkit.py init
   ```

   This writes `.agents/toolkit.json`. It pins the release you ran it from and selects all the
   shipped instructions, the `c4-architecture`, `ready` and `bigfoot` skills, the role briefs and both targets
   (`agents`, `claude`). Remove what you don't want. `mcp` stays empty: the toolkit
   ships no MCP servers yet (a fork can define its own, see `mcp/README.md`). `--source` and
   `--ref` pin another source or ref.

   `install`, `upgrade` and `check` run the code of the toolkit the manifest names, so they accept
   only a source you approved. The official source needs no approval when you start a copy of an
   official release. A fork, a mirror, an SSH address or a local folder is approved once by each
   person, on each machine and in each CI job:

   ```sh
   git config --global --add agent-toolkit.approvedSource "https://example.org/your-fork.git"
   ```

   This does not make it safe to work on a branch you do not trust: its tests and its hooks are
   its author's code too.

3. **Install**, after a preview:

   ```sh
   python ~/agent-toolkit-v0.10.0/agent-toolkit.py install --dry-run
   python ~/agent-toolkit-v0.10.0/agent-toolkit.py install
   ```

   - **Your `AGENTS.md` and `CLAUDE.md`.** `install` creates `AGENTS.md` from the template, or
     adds the managed block to yours. If you already have a `CLAUDE.md` with content, choose
     `--migrate-claude-md` (move its content into `AGENTS.md`) or `--keep-claude-md` (keep it
     and add the `@AGENTS.md` import).
   - **Items you do not select.** In a terminal, `install` asks yes or no about each item the release
     offers and the manifest does not select, unless your repository already has it. Enter means no. Add one later with `install --add <name>`.
   - **Hand copies of a selected skill or role.** These are refused until you pass
     `--adopt <name>`, which shows the diff first.
   - **OpenSpec skills and marker files.** They are left alone.

4. **Write your repository's facts** (commands, architecture, conventions) in `AGENTS.md` above
   the managed block. Then commit the manifest, the lock and the generated files together.

   If you installed the `ready` skill, also list your test and lint commands in
   `.agents/ready.json`, so that its script can run them before each review:

   ```json
   {"commands": [{"name": "tests", "run": ["{python}", "-m", "unittest"], "timeout": 900}]}
   ```

   They run with your permissions and without a shell. The format is in the
   [skill](skills/ready/SKILL.md).

   The `security-scan` skill is not selected, because it needs programs the toolkit does not ship. It
   tells agents how to scan for leaked secrets and vulnerable dependencies, and what to do with each
   finding. To use it, add `security-scan` to `skills` and run `install`, or do both in one step with
   `install --add security-scan`. Then install the scanners yourself, unless your repository already has its
   own. The [skill](skills/security-scan/SKILL.md) recommends two, and each works without the other:
   - [Betterleaks](https://github.com/betterleaks/betterleaks) finds leaked secrets, and is useful in any
     repository.
   - [OSV-Scanner](https://google.github.io/osv-scanner/) finds vulnerable dependencies, and is useful where
     there are dependency files.

5. **Run `check` before every merge**, by hand or in a git hook (such as `pre-push`) that your
   repository sets up:

   ```sh
   python ~/agent-toolkit-v0.10.0/agent-toolkit.py check
   ```

   To make it automatic, install the toolkit's pre-push hook, which refuses a push when `check`
   fails. It checks the working tree, so commit or undo edits to generated files before pushing.
   Add the hook once, in a POSIX shell (Git Bash on Windows), and commit it:

   ```sh
   mkdir -p .githooks
   cp ~/agent-toolkit-v0.10.0/templates/consumer/hooks/pre-push .githooks/pre-push
   echo '.githooks/* text eol=lf' >> .gitattributes
   git add .gitattributes .githooks/pre-push && git update-index --chmod=+x .githooks/pre-push
   ```

   Then each person, once per clone, runs `git config core.hooksPath .githooks` and sets
   `AGENT_TOOLKIT` permanently to the path of their `agent-toolkit.py`. Set it where every git
   client sees it, not only in one shell: in the shell profile (`export
   AGENT_TOOLKIT="$HOME/agent-toolkit-v0.10.0/agent-toolkit.py"`), or on Windows in the user
   environment (in PowerShell:
   `setx AGENT_TOOLKIT "$env:USERPROFILE\agent-toolkit-v0.10.0\agent-toolkit.py"`).
   The hook uses the first Python 3.11+ among `python3`, `python` and `py`; set
   `AGENT_TOOLKIT_PYTHON` to use another one.

   `check` exits 1 when a generated file, the managed block, the `CLAUDE.md` import, a managed
   `.mcp.json` entry or the lock differs from what the pinned commit produces.

**Claude plugin (optional, per user).** Claude Code users can also get the skills and the role
agents as the `team-workflow` plugin, without `install`:

```
/plugin marketplace add JasperVanLeeuwen/agent-toolkit#v0.10.0
/plugin install team-workflow@agent-toolkit
```

On Claude Code 2.1.275 or later, one line does both:
`/plugin install team-workflow --marketplace JasperVanLeeuwen/agent-toolkit#v0.10.0`.

To offer the plugin to everyone who opens a repository that does not install the toolkit, merge
`adapters/claude/settings.json` into its `.claude/settings.json`. A repository that installs the
toolkit with the `claude` target merges `adapters/claude/settings-recommended.json` instead
(Superpowers only), or every toolkit skill loads twice. The plugin carries no `AGENTS.md`
instructions and `check` cannot see it, so `install` stays the supported route. See
`adapters/claude/README.md`.

## Upgrading

```sh
git clone --quiet --depth 1 --branch v0.10.0 https://github.com/JasperVanLeeuwen/agent-toolkit.git ~/agent-toolkit-v0.10.0
python ~/agent-toolkit-v0.10.0/agent-toolkit.py upgrade v0.10.0 --dry-run
python ~/agent-toolkit-v0.10.0/agent-toolkit.py upgrade v0.10.0
```

`upgrade <ref>` sets `ref` in the manifest and reinstalls from it, in one step. The ref is a plain tag,
branch or commit name (ASCII letters, digits and `. _ / @ + -`):
- **Whose code runs.** The new ref's own code does the install, whichever toolkit copy you start
  it from.
- **When it refuses or fails.** The manifest is left exactly as it was. That happens, for
  example, when a generated file was edited by hand or the ref doesn't exist. `install`'s
  options (`--add`, `--adopt`, `--migrate-claude-md`, `--keep-claude-md`, `--manifest`, `--cache-dir`) are
  passed on.
- **What it asks.** In a terminal, it asks yes or no about each item the new release offers and the
  manifest does not select, before it changes anything. Enter means no. Without a terminal (an agent,
  CI) it never waits: it lists them, and an agent should ask you which ones to add. A `--dry-run` lists
  them too. What your repository already has, hand copies included, is not asked about. An item you
  left out comes up again at the next release.
- **What an item needs.** Some skills need programs that the toolkit does not install. An offer says so, and
  when that is new for a skill you already use, the output tells you once.
- **Links.** `install`, `upgrade` and `check` never work through a link in the places the toolkit manages,
  so a branch cannot make them change files elsewhere. They name each link: replace it with a real file
  or folder. Your own links in other places are left alone.
- **What changes in the manifest.** The `ref` value and the items you chose; your formatting stays.

Before you commit, read the [changelog](CHANGELOG.md) entries between the two releases for
migration notes. Some steps stay with you:

- **Items you left out.** Nothing is selected without your answer. Add one later with
  `install --add <name>`.
- **The hook.** If the release changed `templates/consumer/hooks/pre-push`, copy it into
  `.githooks/` again.
- **Claude settings.** If you pasted a Claude settings snippet, paste the new release's snippet
  (see `adapters/claude/README.md`).
- **Your own notes.** Don't list generated files in `AGENTS.md`; point at
  `.agents/toolkit.lock.json`, which lists them and stays current.

Then commit the manifest, lock and generated files as one change, so the review shows exactly
what the upgrade does.

## Workflow

**How a change reaches a consumer.**

1. **Made here.** Every change to shared content or tooling is an OpenSpec change in a worktree of
   this repository, reviewed and merged to `main` (see `AGENTS.md`).
2. **Released.** A release tags `main` as `v<version>`, after the tests and `validate --strict`
   pass, and the changelog says what changed and what consumers must do.
3. **Taken by each consumer when it chooses**, with `upgrade <ref>`, as one reviewed commit
   (see [Upgrading](#upgrading)). Nothing reaches a consumer before that.
4. **Kept honest by `check`**, which the consumer runs before every merge, by hand or with the
   pre-push hook. It catches generated content that differs from the pinned release, such as a
   hand-edited file, a changed managed block or a stale lock (see [Adoption](#adoption), step 5).

**What the installed instructions ask an agent to do.** With the template's selection, work in a
consumer repository goes through these steps. The last column names the instruction
fragment (`instructions/`) or role brief (`roles/`) that describes the step. The consumer's own
`AGENTS.md` can make any step more specific.

| Step | What happens | Described in |
| --- | --- | --- |
| Branch | Its own branch, in a git worktree outside the repository folder; never the main branch. | `git` |
| Plan | For anything beyond a small, obvious fix, write down what will change and why, and agree on it with the person who owns the decision. With OpenSpec, the plan is a change and its `tasks.md`. Have a large or risky plan reviewed first. | `workflow`, `openspec`, `plan-reviewer` |
| Build | A failing test first, then the code. Small commits. Ask before adding a dependency. Update the architecture diagrams when the structure changes. | `testing`, `git`, `dependencies`, `architecture-docs` |
| Record | A changelog line under `## Unreleased` for a user-visible change; an ADR for a lasting decision. | `decisions-and-changelog` |
| Show the evidence | Run the tests and checks and show their output before saying the work is done. The `ready` skill checks the branch and runs the listed commands in one go. | `core`, `testing`, `workflow`, `ready` |
| Review | A review before merging or archiving. A security review as well when the change touches authentication, secrets, permissions or untrusted input, or adds shell calls or dependencies. | `workflow`, `reviewer`, `security-reviewer` |
| Owner review | Show the owner what the change does, the review's findings and what was done about each, and the evidence; merge or archive once they approve. | `workflow` |
| Merge | Only after the owner's approval. With OpenSpec, archive the change on the branch first. Push only when asked. | `git`, `workflow`, `core` |

Where the Superpowers skills are available, the `superpowers` fragment names a skill for most
steps; without them, the steps hold as written.

**What you do.** The agent takes most of the steps above by itself: the worktree, the tests,
the commits, the changelog line, the review (usually by a subagent), the archive and, once you
approve, the merge. If the repository has the pre-push hook, it runs `check` on every push;
otherwise run `check` before merging (see [Adoption](#adoption), step 5). This is what is left to
you, the person who owns the work. For one piece of work told step by step, see
[docs/using-the-toolkit.md](docs/using-the-toolkit.md).

- **Once per repository:** run `init` and `install`, write the repository's facts (Commands,
  Architecture, Conventions) in `AGENTS.md` above the managed block, list your test commands in
  `.agents/ready.json`, and commit. Optionally add
  the pre-push hook (Adoption, step 5) and, for Claude Code, merge
  `adapters/claude/settings-recommended.json` into `.claude/settings.json`.
- **Once per clone, per person:** if the repository has the pre-push hook, clone the toolkit at
  the pinned release (Adoption, step 1), run `git config core.hooksPath .githooks` and set
  `AGENT_TOOLKIT` to that copy's `agent-toolkit.py`. In Claude Code, trust the folder; if the
  repository has the settings snippet, run `claude plugin install superpowers@superpowers-dev`
  (optional; see `adapters/claude/README.md`).

For each piece of work:

| You | When |
| --- | --- |
| Ask for an outcome ("add CSV export to the reports page") | At the start |
| Answer its questions when a choice is yours | While it explores |
| Approve the plan (with OpenSpec, the proposal and `tasks.md`), or ask for changes | Before any code is written, for anything beyond a small, obvious fix |
| Say yes or no when it asks about a new dependency, a push, a delete or a publish, and answer your tool's permission prompts | Now and then while it builds |
| Owner review: read its summary (what the change does, the review's findings and what was done about each, the test and check output), then approve or ask for changes | When the work is done and reviewed |
| Push the merged main branch, if you want it pushed; it asks before pushing. Where your Conventions say changes go through pull requests, it pushes the branch and opens one instead of merging locally. | After the owner review |

Your approval in the owner review is also the request to merge, so you are not asked twice. To
skip the wait, say "merge when the review passes" at the start; you still get the summary when it
merges.

**To hand a piece of work over and walk away**, ask for bigfoot by name: "bigfoot: add CSV export to
the reports page". The agent asks one round of questions, then plans, builds, has the plan and the
result reviewed, and archives on its branch without asking again. It stops before the merge and
shows you one summary, with every decision it made for you to overrule. A push, a delete or a new
dependency still waits for your approval, and your tool's permission prompts still appear. Only your
request should start it, but that is an instruction, not a technical lock. See the
[bigfoot skill](skills/bigfoot/SKILL.md).

Now and then:

- **`check` fails on a push.** Undo the hand edit, or have the fix made in the toolkit (see
  below).
- **A new toolkit release.** Run (or ask the agent for) `upgrade <ref>`, read the changelog's
  migration notes, do the steps it leaves to you, then review the result and commit it as one
  change (see [Upgrading](#upgrading)).

**When something needs to change.**

- **A generated file or the managed block is wrong, or misses a rule every repository needs.**
  Fix it in the toolkit, as a change here, release, and upgrade. Never edit the copy: `check`
  fails on it, and `install` refuses to update a hand-edited file until you discard the edit or
  run `install --adopt <name>`, which overwrites it. A hand edit inside the managed block is
  simply replaced.
- **A rule only one repository needs** goes in that repository's `AGENTS.md`, outside the managed
  block. Where it is more specific than a toolkit rule, agents follow it.
- **A fragment (other than `core`, which is always installed), skill, role or MCP server a
  repository doesn't want** comes out of its manifest. The next `install` removes the generated
  copy, unless the copy was edited by hand: then it stops and says so.

## Adding a skill

1. Work in a git worktree of this repository, plan the change with OpenSpec, and write tests
   first (see `AGENTS.md`).
2. Create `skills/<name>/SKILL.md`. `<name>` is lowercase letters, digits and hyphens, matches
   the folder, and does not start with `openspec`. The frontmatter needs `name` and a
   `description` that says what the skill does and when to use it ("Use when ..."). Only the
   YAML subset the parser accepts is allowed; `validate` names the line of anything else.
   Supporting files go beside `SKILL.md` and are linked with relative links. If the skill needs
   something the toolkit does not install, such as a scanner, name it in the optional
   `compatibility` field, in at most 500 characters: `install` and `upgrade` show that text to
   consumers.
3. Run `python agent-toolkit.py validate --strict` and `python -m unittest`.
4. To offer the skill to new consumers, add it to `templates/consumer/toolkit.json`. Existing
   consumers add it to their own manifest's `skills` list.
5. Add a line to `CHANGELOG.md` under `## Unreleased`.

Role briefs work the same way under `roles/<name>.md`. After adding or removing one, run
`python agent-toolkit.py generate`, which updates the Claude plugin manifest.

## Vendoring a skill

To bring in a skill from another repository, check its license first, then:

```sh
python agent-toolkit.py vendor add <name> --source <git-url> --subpath <folder> --commit <sha-or-tag> --license <SPDX-id>
```

- **What it copies.** The folder at that commit goes to `skills/<name>/` (or `--path`). If the
  folder has no license file, the upstream root license file is copied in.
- **What it records.** The full commit, the source, the subpath and the license go in
  `vendor/vendor.json`.
- **What it shows.** The diff and the upstream license line. `--dry-run` shows them and writes
  nothing.

To move to a newer upstream commit:

```sh
python agent-toolkit.py vendor update <name> --commit <sha-or-tag>
```

Don't edit vendored files in place. `vendor/vendor.json` records a hash of every vendored file,
and `validate` reports any file that was changed, added or removed since. If a local change is
unavoidable, list it in that entry's `localChanges` and run
`python agent-toolkit.py vendor record <name>` to record the files as they now are. `record` refuses
until `localChanges` has changed since the last record, but it cannot tell whether the listing
covers the edit: a reviewer checks that in the `vendor.json` diff. `vendor update` refuses to
overwrite listed changes unless you pass `--force`. `validate` also checks every vendored entry's
fields and license file. Every file in a vendored folder counts, untracked ones too, so remove
stray files such as `.DS_Store` before you run `validate`.

## Adding an adapter

An adapter tells one agent tool where the neutral content is.

1. **Check the tool's current official docs** for where it discovers instructions, skills, MCP
   config and settings. These paths change.
2. **Write `adapters/<tool>/README.md`.** List the paths, what the tool reads by itself, and what
   it needs from a consumer. Include a `Docs checked: YYYY-MM-DD` line and an HTTPS link to
   each source. `validate` requires both.
3. **If the tool reads files the toolkit must write,** add a target:
   - add it to `TARGETS` in `agent_toolkit/manifest.py`;
   - give it its paths in the install plan;
   - test it with the OpenSpec fixture unchanged;
   - document the target in the adapter notes and in the changelog.

   If the tool reads `AGENTS.md` or `.agents/skills/` already, the notes are the whole adapter.
4. **If it needs a generated file in this repository,** as Claude's plugin manifests are, extend
   `generate`. Don't commit a hand-written copy; `validate` fails when a generated file is stale.

The repository root is also the Claude plugin root. Never add `hooks/`, `commands/`, `agents/`,
`output-styles/`, `bin/`, `monitors/`, `.mcp.json` or `.lsp.json` there: Claude would load them
into every user's plugin. `validate` enforces this.

## Development

Run the tests with `python -m unittest` and the content checks with
`python agent-toolkit.py validate --strict`. There is no CI service: before each release both run
locally on every system and Python available, Python 3.11 included, and the changelog records
where (`Tested:`). This repository also installs its own toolkit from a release tag, so
`python agent-toolkit.py check` is part of the evidence for every change. `AGENTS.md` has the
rules for changing this repository. The `docs/roadmap.md` file lists what is done, what is planned
and the known gaps.
